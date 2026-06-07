"""
Decision engine for the AgentID buyer agent.

Wraps the BedrockClient with:
  - Structured prompt formatting from ScoreResult dicts
  - Score floor enforcement (reject sellers below threshold)
  - Demo-readable terminal output with tier/stake/fee info
  - Returns a clean {chosen_address, reason, score} dict
"""

from __future__ import annotations

import logging
from typing import Any

from bedrock_client import BedrockClient

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Tier display helpers (mirrors middleware/models/score.py constants)
# ─────────────────────────────────────────────────────────────────────────────

_TIER_FEE: dict[str, str] = {
    "Elite": "0.05%",
    "Verified": "0.05%",
    "Trusted": "0.10%",
    "Reliable": "0.15%",
    "Scout": "0.30%",
}

_TIER_COLOUR_LABEL: dict[str, str] = {
    "Elite": "gold",
    "Verified": "teal",
    "Trusted": "purple",
    "Reliable": "blue",
    "Scout": "gray",
}


def _stake_display(stake_dict: dict[str, Any] | int) -> str:
    """
    Format stake info for the demo terminal line.
    Accepts either a dict (from middleware response) or raw microALGO int.
    """
    if isinstance(stake_dict, dict):
        micro_algo = stake_dict.get("algo_amount", 0)
        xalgo = stake_dict.get("xalgo_balance", 0)
    else:
        micro_algo = int(stake_dict)
        xalgo = 0

    algo = micro_algo / 1_000_000
    if xalgo:
        xalgo_display = xalgo / 1_000_000
        return f"{algo:.0f} ALGO ({xalgo_display:.0f} xALGO)"
    return f"{algo:.0f} ALGO"


def _fee_tier_display(score_data: dict[str, Any]) -> str:
    """
    Determine fee tier from the score response.
    Uses fee_rate if present, otherwise derives from tier name.
    """
    if "fee_rate" in score_data:
        rate = float(score_data["fee_rate"])
        return f"{rate * 100:.2f}%"
    tier = score_data.get("tier", score_data.get("tier_name", "Scout"))
    return _TIER_FEE.get(tier, "0.30%")


# ─────────────────────────────────────────────────────────────────────────────
# Main decision engine
# ─────────────────────────────────────────────────────────────────────────────

class DecisionEngine:
    """
    Evaluates seller candidates with AgentID scores and uses AWS Bedrock
    Claude Haiku to select the optimal seller for a payment transaction.

    Terminal output matches the exact demo format specified in the project spec.
    """

    def __init__(
        self,
        bedrock_client: BedrockClient,
        score_floor: int = 60,
    ) -> None:
        self.bedrock = bedrock_client
        self.score_floor = score_floor

    def evaluate_and_select(
        self,
        scored_sellers: list[dict[str, Any]],
        seller_labels: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """
        Evaluate all scored sellers, enforce the score floor, and use Bedrock
        to select the best candidate.

        Args:
            scored_sellers: List of score response dicts from middleware
                            (each with 'address', 'score', 'tier', 'stake', etc.)
            seller_labels:  Optional mapping of address → display label,
                            e.g. {"ADDR...": "seller-A"}

        Returns:
            {
                "chosen_address": str,
                "reason": str,
                "score": int,
            }

        Raises:
            ValueError if no sellers pass the score floor.
        """
        labels = seller_labels or {}

        # ── Step 1: Print scores and enforce floor ────────────────────────────
        eligible: list[dict[str, Any]] = []

        for seller in scored_sellers:
            address = seller["address"]
            score = int(seller.get("score", 0))
            tier = seller.get("tier") or seller.get("tier_name", "Scout")
            stake = seller.get("stake", 0)
            attestations = seller.get("attestations", {})
            euro_attested = (
                attestations.get("euro_attested", False)
                if isinstance(attestations, dict)
                else False
            )
            fee_tier = _fee_tier_display(seller)
            stake_str = _stake_display(stake)
            label = labels.get(address, _short_addr(address))

            if score >= self.score_floor:
                print(
                    f"  score: {score} → threshold met (floor: {self.score_floor})"
                    f"  tier: {tier}"
                    f"  fee-tier: {fee_tier}"
                    f"  stake: {stake_str}"
                )
                # Build normalised entry for Bedrock
                eligible.append({
                    "address": address,
                    "score": score,
                    "tier": tier,
                    "stake": (
                        stake.get("algo_amount", 0)
                        if isinstance(stake, dict) else int(stake)
                    ),
                    "euro_attested": euro_attested,
                    "_label": label,
                })
            else:
                print(
                    f"  score: {score} → threshold not met (floor: {self.score_floor})"
                    f"  tier: {tier}"
                )
                print(
                    f"  402 Insufficient Trust Score → skipping, trying next provider"
                )

        if not eligible:
            raise ValueError(
                f"No sellers passed the score floor of {self.score_floor}. "
                "Cannot proceed with payment."
            )

        # If only one eligible seller, skip the AI call
        if len(eligible) == 1:
            chosen = eligible[0]
            result: dict[str, Any] = {
                "chosen_address": chosen["address"],
                "reason": f"Only one seller above score floor ({self.score_floor}): "
                          f"{chosen['_label']} with score {chosen['score']}.",
                "score": chosen["score"],
            }
            self._print_decision(result, labels)
            return result

        # ── Step 2: Ask Bedrock to choose ─────────────────────────────────────
        logger.debug("Sending %d eligible sellers to Bedrock for selection", len(eligible))
        result = self.bedrock.select_seller(eligible)
        self._print_decision(result, labels)
        return result

    @staticmethod
    def _print_decision(result: dict[str, Any], labels: dict[str, str]) -> None:
        """Print the AI reasoning in demo-readable format."""
        address = result.get("chosen_address", "")
        label = labels.get(address, _short_addr(address))
        score = result.get("score", "?")
        reason = result.get("reason", "")

        print(f"\n  AI decision → {label} (score: {score})")
        print(f"  reasoning: {reason}")


    def select(self, qualified: list[dict]) -> dict | None:
        """
        Simplified selector used by buyer_agent.py.
        Expects list of score dicts with _address and _label set.
        """
        if not qualified:
            return None
        labels = {r["_address"]: r.get("_label", "") for r in qualified}
        for r in qualified:
            r.setdefault("address", r["_address"])
        try:
            return self.evaluate_and_select(qualified, seller_labels=labels)
        except ValueError:
            return None
        except Exception as exc:
            logger.error("Bedrock selection error — falling back to highest score: %s", exc)
            print(f"  Bedrock unavailable ({type(exc).__name__}) — selecting highest-score seller")
            best = max(qualified, key=lambda s: s.get("score", 0))
            return {
                "chosen_address": best["_address"],
                "reason": f"Fallback (Bedrock error): highest score selected",
                "score": best.get("score", 0),
            }


def evaluate_sellers(
    scored_sellers: list[dict[str, Any]],
    score_floor: int = 60,
    seller_labels: dict[str, str] | None = None,
    bedrock_client: BedrockClient | None = None,
) -> dict[str, Any]:
    """
    Convenience function: build a DecisionEngine and run evaluation in one call.

    If bedrock_client is None, a new one is created using environment variables.
    """
    client = bedrock_client or BedrockClient()
    engine = DecisionEngine(bedrock_client=client, score_floor=score_floor)
    return engine.evaluate_and_select(scored_sellers, seller_labels=seller_labels)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _short_addr(address: str) -> str:
    if len(address) >= 8:
        return f"{address[:4]}...{address[-4:]}"
    return address
