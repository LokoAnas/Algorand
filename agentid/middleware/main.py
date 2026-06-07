"""
AgentID Middleware — FastAPI x402 payment interceptor.
Port: 8000

Architecture:
  - x402 payment middleware gates /api/trust/query (costs $0.01 USDC)
  - AgentID trust check middleware enforces access tier floors
  - Atomic group builder composes payment + score_update per settlement
  - All X-AgentID-* headers injected on every response
"""

from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

# Make middleware root importable
sys.path.insert(0, str(Path(__file__).parent))

from config import get_settings
from routes import trust_router, health_router, bazaar_router, stream_router, admin_router, logs_router
from agentid_x402.payment_middleware import (
    agentid_trust_check_middleware,
    get_avm_scheme_registration,
    get_protected_routes,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

# Attach JSONL handler so all middleware logs appear in the Logs page
from logger import attach_json_handler  # noqa: E402
attach_json_handler(logging.getLogger(), source="middleware")


@asynccontextmanager
async def lifespan(app: FastAPI):
    s = get_settings()
    logger.info("AgentID Middleware starting on port %d", s.middleware_port)
    logger.info("Network: %s", s.network)
    logger.info("Contract App ID: %d", s.contract_app_id)
    logger.info("Facilitator: %s", s.facilitator_url)
    logger.info("USDC ASA ID: %d", s.usdc_asa_id)
    logger.info("EURO ASA ID: %d (0 = placeholder)", s.euro_asa_id)

    if s.contract_app_id == 0:
        logger.warning("CONTRACT_APP_ID not set — score queries will return defaults")
    if s.avm_address == "":
        logger.warning("AVM_ADDRESS not set — x402 payment routing disabled")

    yield

    logger.info("AgentID Middleware shutting down")


def create_app() -> FastAPI:
    s = get_settings()

    app = FastAPI(
        title="AgentID Trust Middleware",
        description="Proof-of-Excellence trust layer for x402 AI agent payments on Algorand",
        version="1.0.0",
        lifespan=lifespan,
    )

    # CORS — open during hackathon for UI on :5173
    # NOTE: must be added AFTER all other middleware so it wraps them all
    # and injects Access-Control headers even on 402 responses from x402 middleware.
    EXPOSED_HEADERS = ",".join([
        "payment-required",
        "X-AgentID-Score", "X-AgentID-Tier", "X-AgentID-Tier-Index",
        "X-AgentID-Fee-Rate", "X-AgentID-Settlement-Count", "X-AgentID-Dispute-Count",
        "X-AgentID-Stake", "X-AgentID-Stake-APY", "X-AgentID-Caution",
        "X-AgentID-Cached", "X-AgentID-Last-Block", "X-AgentID-Required-Score",
        "X-AgentID-Badge",
    ])

    # x402 payment middleware — added first so trust floor wraps it (last-added = outermost in Starlette)
    if s.avm_address:
        from x402.http.middleware.fastapi import payment_middleware_from_config
        from x402.mechanisms.avm.exact.register import register_exact_avm_server
        from x402.http import HTTPFacilitatorClient

        routes = get_protected_routes(
            receiver_address=s.avm_address,
            score_floor=s.default_score_floor,
        )
        scheme_reg = get_avm_scheme_registration(s.avm_address)
        facilitator = HTTPFacilitatorClient({"url": s.facilitator_url})

        app.middleware("http")(
            payment_middleware_from_config(
                routes=routes,
                schemes=[scheme_reg],
                facilitator_client=facilitator,
            )
        )

    # AgentID trust floor check — added after x402 so it runs before payment (last-added = outermost)
    # Request flow: cors → trust_floor → payment → handler
    @app.middleware("http")
    async def trust_floor_middleware(request: Request, call_next) -> Response:
        return await agentid_trust_check_middleware(
            request,
            call_next,
            score_floor=s.default_score_floor,
        )

    # Outermost CORS middleware — added last so it wraps everything including x402
    # This ensures Access-Control headers appear on 402 responses too.
    @app.middleware("http")
    async def cors_middleware(request: Request, call_next) -> Response:
        origin = request.headers.get("origin", "")
        if request.method == "OPTIONS":
            from fastapi.responses import Response as FastResponse
            return FastResponse(
                status_code=200,
                headers={
                    "Access-Control-Allow-Origin": origin or "*",
                    "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
                    "Access-Control-Allow-Headers": "*",
                    "Access-Control-Expose-Headers": EXPOSED_HEADERS,
                    "Access-Control-Max-Age": "600",
                },
            )
        response = await call_next(request)
        response.headers["Access-Control-Allow-Origin"] = origin or "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Access-Control-Expose-Headers"] = EXPOSED_HEADERS
        return response

    # Routers
    app.include_router(trust_router)
    app.include_router(health_router)
    app.include_router(bazaar_router)
    app.include_router(stream_router)
    app.include_router(admin_router)
    app.include_router(logs_router)

    @app.get("/")
    async def root():
        return {
            "service": "AgentID Trust Middleware",
            "version": "1.0.0",
            "endpoints": {
                "trust_query": "GET /api/trust/query?agent={address}",
                "health": "GET /health",
                "discovery": "GET /.well-known/x402",
            },
        }

    return app


app = create_app()

if __name__ == "__main__":
    s = get_settings()
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=s.middleware_port,
        reload=False,
        log_level="info",
    )
