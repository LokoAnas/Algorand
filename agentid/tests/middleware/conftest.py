"""
Conftest for middleware tests.

Sets up sys.path so that middleware modules are importable while avoiding
the naming conflict between middleware/x402/ and the installed x402-avm package.
"""

import sys
import importlib
import importlib.util
from pathlib import Path

MIDDLEWARE = Path(__file__).parent.parent.parent / "middleware"

# Add middleware root to path (makes config, agentid, algorand, etc. importable)
if str(MIDDLEWARE) not in sys.path:
    sys.path.insert(0, str(MIDDLEWARE))

# Ensure the real x402 package (x402-avm) takes precedence over middleware/x402/
# by loading it before sys.path is searched
try:
    import importlib.metadata
    # Force the installed x402 package to be the canonical one
    # by importing it before the local middleware/x402/ can shadow it
    real_x402_path = None
    for p in sys.path:
        candidate = Path(p) / "x402" / "mechanisms"
        if candidate.exists():
            real_x402_path = str(Path(p))
            break
    if real_x402_path and real_x402_path not in sys.path:
        sys.path.append(real_x402_path)
except Exception:
    pass
