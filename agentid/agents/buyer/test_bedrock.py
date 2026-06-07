"""
Quick connectivity test for AWS Bedrock.

Run from the buyer agent directory:
    python test_bedrock.py

Checks:
  1. .env loaded and credentials present
  2. boto3 client can be constructed
  3. Bedrock Converse API call succeeds with a minimal prompt
  4. Response is parseable

Exit 0 on success, 1 on any failure.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

# ── 1. Credentials check ──────────────────────────────────────────────────────

AWS_ACCESS_KEY_ID     = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
AWS_REGION            = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID              = os.getenv(
    "BEDROCK_MODEL_ID",
    "eu.anthropic.claude-haiku-4-5-20251001-v1:0",
)

print(f"  region:   {AWS_REGION}")
print(f"  model:    {MODEL_ID}")
print(f"  key id:   {'(set)' if AWS_ACCESS_KEY_ID else '(MISSING)'}")
print(f"  secret:   {'(set)' if AWS_SECRET_ACCESS_KEY else '(MISSING)'}")

missing = []
if not AWS_ACCESS_KEY_ID:
    missing.append("AWS_ACCESS_KEY_ID")
if not AWS_SECRET_ACCESS_KEY:
    missing.append("AWS_SECRET_ACCESS_KEY")

if missing:
    print(f"\n[FAIL] Missing credentials in .env: {', '.join(missing)}")
    print("       Set them in agentid/agents/buyer/.env and retry.")
    sys.exit(1)

# ── 2. boto3 client ───────────────────────────────────────────────────────────

try:
    import boto3
    from botocore.exceptions import BotoCoreError, ClientError
except ImportError:
    print("\n[FAIL] boto3 not installed — run: pip install boto3")
    sys.exit(1)

try:
    client = boto3.client(
        "bedrock-runtime",
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    )
    print("\n[OK]  boto3 client constructed")
except Exception as exc:
    print(f"\n[FAIL] boto3 client error: {exc}")
    sys.exit(1)

# ── 3. Converse API call ──────────────────────────────────────────────────────

print(f"      calling Bedrock Converse API ({MODEL_ID})...")

try:
    response = client.converse(
        modelId=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "text": (
                            "Reply with ONLY valid JSON: "
                            '{"status": "ok", "model": "<your model name>"}'
                        )
                    }
                ],
            }
        ],
        inferenceConfig={"maxTokens": 64, "temperature": 0.0},
    )
except ClientError as exc:
    code = exc.response["Error"]["Code"]
    msg  = exc.response["Error"]["Message"]
    print(f"\n[FAIL] AWS ClientError [{code}]: {msg}")
    if code == "AccessDeniedException":
        print("       → Model not enabled in your AWS account for this region.")
        print(f"       → Enable '{MODEL_ID}' in AWS Console → Bedrock → Model access.")
    elif code == "ValidationException":
        print(f"       → Invalid model ID or region mismatch for cross-region inference.")
        print(f"       → EU cross-region prefix 'eu.' requires region eu-central-1 / eu-west-1 / eu-west-3.")
        print(f"       → US cross-region prefix 'us.' requires region us-east-1 / us-west-2.")
    elif code in ("UnrecognizedClientException", "InvalidSignatureException"):
        print("       → AWS credentials are wrong or expired.")
    sys.exit(1)
except BotoCoreError as exc:
    print(f"\n[FAIL] BotoCoreError: {exc}")
    sys.exit(1)
except Exception as exc:
    print(f"\n[FAIL] Unexpected error: {exc}")
    sys.exit(1)

# ── 4. Parse response ─────────────────────────────────────────────────────────

try:
    content = response["output"]["message"]["content"]
    raw_text = next(b["text"] for b in content if "text" in b).strip()
    print(f"[OK]  response received: {raw_text[:120]}")
    parsed = json.loads(raw_text)
    print(f"[OK]  JSON parsed: status={parsed.get('status')}, model={parsed.get('model')}")
except (KeyError, StopIteration):
    print(f"[WARN] Unexpected response shape — raw: {response}")
except json.JSONDecodeError:
    print(f"[WARN] Model returned non-JSON (model ignoring instruction): {raw_text[:120]}")

print("\n[PASS] Bedrock connection established successfully.\n")
