"""
AWS Bedrock wrapper for the AgentID buyer agent.

Uses the Bedrock Converse API (model-agnostic) with Claude Haiku to select
the best seller agent from a list of scored candidates.

Model is read from BEDROCK_MODEL_ID env var. Use cross-region inference prefixes:
  eu.anthropic.claude-haiku-4-5-20251001-v1:0  — EU regions (eu-central-1, etc.)
  us.anthropic.claude-haiku-4-5-20251001-v1:0  — US regions
  anthropic.claude-haiku-4-5-20251001-v1:0     — direct (model must be enabled in region)
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────────────────────

# Cross-region inference profile — eu. prefix routes within EU, us. within US.
# Override via BEDROCK_MODEL_ID env var.
MODEL_ID = os.getenv(
    "BEDROCK_MODEL_ID",
    "eu.anthropic.claude-haiku-4-5-20251001-v1:0",
)

SYSTEM_PROMPT = """\
You are an AI procurement agent for a financial services platform built on Algorand.
Your job is to select the best seller agent from a list of candidates based on their
AgentID trust scores, tier, stake, and EURO attestation status.

Guidelines:
- Prefer agents with higher trust scores (0–100 scale).
- Tier hierarchy (lowest to highest): Scout → Reliable → Trusted → Verified → Elite
- Higher stake (ALGO/xALGO) signals stronger commitment and skin-in-the-game.
- EURO attestation (euro_attested: true) is required for EURO payments — prefer attested agents.
- Avoid agents in the Scout tier if Reliable or above is available.
- Return ONLY a valid JSON object — no prose, no markdown fences, no extra text.

Output format (strict JSON):
{
  "chosen_address": "<Algorand address>",
  "reason": "<one-sentence explanation>",
  "score": <integer score of chosen agent>
}
"""


# ─────────────────────────────────────────────────────────────────────────────
# Bedrock client
# ─────────────────────────────────────────────────────────────────────────────

class BedrockClient:
    """
    Thin wrapper around AWS Bedrock Converse API.

    Instantiate once and reuse; boto3 sessions are thread-safe.
    """

    def __init__(
        self,
        region: str | None = None,
        aws_access_key_id: str | None = None,
        aws_secret_access_key: str | None = None,
        model_id: str = MODEL_ID,
    ) -> None:
        self.model_id = model_id
        self._region = region or os.getenv("AWS_REGION", "us-east-1")
        _key_id = aws_access_key_id or os.getenv("AWS_ACCESS_KEY_ID", "")
        _secret  = aws_secret_access_key or os.getenv("AWS_SECRET_ACCESS_KEY", "")
        if not _key_id or not _secret:
            logger.warning(
                "AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY not set — "
                "Bedrock calls will fail. Set credentials in buyer/.env."
            )
        self._client = boto3.client(
            "bedrock-runtime",
            region_name=self._region,
            aws_access_key_id=_key_id or None,
            aws_secret_access_key=_secret or None,
        )
        logger.debug("BedrockClient initialised: model=%s region=%s", model_id, self._region)

    def select_seller(self, sellers: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Ask Claude Haiku to choose the best seller from a list of candidates.

        Each seller dict must contain at minimum:
            {
                "address": str,
                "score": int,
                "tier": str,
                "stake": int,          # microALGO
                "euro_attested": bool,
            }

        Returns:
            {
                "chosen_address": str,
                "reason": str,
                "score": int,
            }

        Raises:
            ValueError  — if Bedrock returns unparseable JSON
            ClientError — on AWS API errors
        """
        if not sellers:
            raise ValueError("sellers list is empty — nothing to choose from")

        user_message = _build_selection_prompt(sellers)

        try:
            response = self._client.converse(
                modelId=self.model_id,
                system=[{"text": SYSTEM_PROMPT}],
                messages=[
                    {
                        "role": "user",
                        "content": [{"text": user_message}],
                    }
                ],
                inferenceConfig={
                    "maxTokens": 256,
                    "temperature": 0.0,   # deterministic for production decisions
                    "topP": 1.0,
                },
            )
        except (BotoCoreError, ClientError) as exc:
            logger.error("Bedrock Converse API error: %s", exc)
            raise

        # Extract text from Converse response
        output_text = _extract_converse_text(response)
        logger.debug("Bedrock raw response: %s", output_text)

        return _parse_selection(output_text, sellers)


# ─────────────────────────────────────────────────────────────────────────────
# Prompt & response helpers
# ─────────────────────────────────────────────────────────────────────────────

def _build_selection_prompt(sellers: list[dict[str, Any]]) -> str:
    """Format seller list into a structured prompt string."""
    lines = ["Available seller agents:"]
    for i, s in enumerate(sellers, 1):
        stake_algo = s.get("stake", 0) / 1_000_000  # microALGO → ALGO
        euro_flag = "YES" if s.get("euro_attested", False) else "NO"
        fee_rate_pct = _tier_to_fee_pct(s.get("tier", "Scout"))
        lines.append(
            f"  [{i}] address={s['address']}"
            f"  score={s.get('score', 0)}"
            f"  tier={s.get('tier', 'Scout')}"
            f"  stake={stake_algo:.2f} ALGO"
            f"  euro_attested={euro_flag}"
            f"  fee={fee_rate_pct}"
        )

    lines.append(
        "\nChoose the single best seller for a USDC + EURO payment. "
        "Respond with ONLY the JSON object — no explanation outside the JSON."
    )
    return "\n".join(lines)


def _extract_converse_text(response: dict[str, Any]) -> str:
    """Pull the assistant text out of a Bedrock Converse response."""
    try:
        content = response["output"]["message"]["content"]
        for block in content:
            if "text" in block:
                return block["text"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        logger.error("Unexpected Converse response shape: %s", exc)
    return ""


def _parse_selection(raw: str, sellers: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Parse the model's JSON output. Falls back to highest-score seller if
    the JSON is invalid, to keep the demo running even on model quirks.
    """
    # Strip markdown fences if the model ignores system instructions
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(
            ln for ln in lines if not ln.startswith("```")
        ).strip()

    try:
        data = json.loads(text)
        # Validate required fields
        if "chosen_address" not in data:
            raise ValueError("Missing chosen_address in model response")
        if "reason" not in data:
            data["reason"] = "No reason provided by model"
        if "score" not in data:
            # Look up score from sellers list
            for s in sellers:
                if s["address"] == data["chosen_address"]:
                    data["score"] = s.get("score", 0)
                    break
        return data
    except (json.JSONDecodeError, ValueError) as exc:
        logger.warning("Could not parse model JSON (%s) — falling back to highest score", exc)
        best = max(sellers, key=lambda s: s.get("score", 0))
        return {
            "chosen_address": best["address"],
            "reason": "Fallback: highest score selected (model response unparseable)",
            "score": best.get("score", 0),
        }


def _tier_to_fee_pct(tier: str) -> str:
    mapping = {
        "Elite": "0.05%",
        "Verified": "0.05%",
        "Trusted": "0.10%",
        "Reliable": "0.15%",
        "Scout": "0.30%",
    }
    return mapping.get(tier, "0.30%")
