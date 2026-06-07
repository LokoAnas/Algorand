.PHONY: install compile deploy seed demo ui test verify clean help

# ── Python interpreter ────────────────────────────────────────────────────────
PYTHON := /opt/homebrew/bin/python3.12

# ── Virtualenv helper ─────────────────────────────────────────────────────────
define create_venv
	@if [ ! -d "$(1)/.venv" ]; then \
		echo "  creating venv for $(1)..."; \
		$(PYTHON) -m venv $(1)/.venv; \
	fi
	@$(1)/.venv/bin/pip install -q --upgrade pip
	@$(1)/.venv/bin/pip install -q -r $(1)/requirements.txt
	@echo "  ✓ $(1)/.venv ready"
endef

# ─────────────────────────────────────────────────────────────────────────────
# install — create all venvs and npm install
# ─────────────────────────────────────────────────────────────────────────────
install:
	@echo "\n==> Installing all dependencies...\n"
	$(call create_venv,contracts)
	$(call create_venv,middleware)
	$(call create_venv,agents/buyer)
	$(call create_venv,agents/seller)
	$(call create_venv,agents/attacker)
	$(call create_venv,agents/seeder)
	@if [ -d "ui" ]; then \
		echo "  installing UI npm packages..."; \
		cd ui && npm install --silent; \
		echo "  ✓ ui/node_modules ready"; \
	fi
	@echo "\n  ✓ All dependencies installed\n"

# ─────────────────────────────────────────────────────────────────────────────
# compile — compile Algorand Python contract to TEAL + ARC artifacts
# ─────────────────────────────────────────────────────────────────────────────
compile:
	@echo "\n==> Compiling AgentID contract...\n"
	@mkdir -p contracts/artifacts
	contracts/.venv/bin/algokit compile python contracts/agentid.py --out-dir contracts/artifacts
	@echo "\n  ✓ Artifacts in contracts/artifacts/\n"

# ─────────────────────────────────────────────────────────────────────────────
# deploy — deploy contract to Algorand testnet
# ─────────────────────────────────────────────────────────────────────────────
deploy:
	@echo "\n==> Deploying to Algorand testnet...\n"
	cd contracts && ../.venv/bin/python deploy/deploy_testnet.py 2>/dev/null || \
		contracts/.venv/bin/python deploy/deploy_testnet.py
	@echo "\n  ✓ Contract deployed — check CONTRACT_APP_ID in .env files\n"

# ─────────────────────────────────────────────────────────────────────────────
# wallets — create and fund all testnet wallets
# ─────────────────────────────────────────────────────────────────────────────
wallets:
	@echo "\n==> Creating testnet wallets...\n"
	$(PYTHON) scripts/create_wallets.py
	@echo "\n  ✓ Wallets created and funded\n"

# ─────────────────────────────────────────────────────────────────────────────
# seed — seed all demo agents (run after deploy)
# ─────────────────────────────────────────────────────────────────────────────
seed:
	@echo "\n==> Seeding demo agents...\n"
	@echo "  Step 1/5: Genesis initialization"
	agents/seeder/.venv/bin/python agents/seeder/seed_genesis.py
	@echo "\n  Step 2/5: Seller-A full history"
	agents/seeder/.venv/bin/python agents/seeder/seed_seller_a.py
	@echo "\n  Step 3/5: Seller-B weak history"
	agents/seeder/.venv/bin/python agents/seeder/seed_seller_b.py
	@echo "\n  Step 4/5: Buyer history"
	agents/seeder/.venv/bin/python agents/seeder/seed_buyer.py
	@echo "\n  Step 5/5: Reputation Sandbox scenarios"
	agents/seeder/.venv/bin/python agents/seeder/run_sandbox_scenarios.py
	@echo "\n  ✓ All agents seeded\n"

# ─────────────────────────────────────────────────────────────────────────────
# demo — start all services via docker-compose
# ─────────────────────────────────────────────────────────────────────────────
demo:
	@echo "\n==> Starting demo services...\n"
	docker-compose up --build
	@echo ""

demo-bg:
	@echo "\n==> Starting demo services (background)...\n"
	docker-compose up --build -d
	@echo "  Services running. Logs: docker-compose logs -f\n"

# ─────────────────────────────────────────────────────────────────────────────
# ui — start Vite dev server on port 5173
# ─────────────────────────────────────────────────────────────────────────────
ui:
	@echo "\n==> Starting UI dev server...\n"
	cd ui && npm run dev

# ─────────────────────────────────────────────────────────────────────────────
# test — run all test suites
# ─────────────────────────────────────────────────────────────────────────────
test:
	@echo "\n==> Running all tests...\n"
	@echo "--- Contract tests ---"
	contracts/.venv/bin/pytest tests/contracts/ -v --tb=short 2>/dev/null || \
		middleware/.venv/bin/pytest tests/contracts/ -v --tb=short
	@echo "\n--- Middleware tests ---"
	middleware/.venv/bin/pytest tests/middleware/ -v --tb=short
	@echo "\n--- Agent tests ---"
	agents/buyer/.venv/bin/pytest tests/agents/ -v --tb=short
	@echo "\n  ✓ All tests complete\n"

# ─────────────────────────────────────────────────────────────────────────────
# verify — check on-chain state before pitch
# ─────────────────────────────────────────────────────────────────────────────
verify:
	@echo "\n==> Verifying on-chain state...\n"
	$(PYTHON) scripts/verify_state.py

# ─────────────────────────────────────────────────────────────────────────────
# xalgo — check xALGO stake status
# ─────────────────────────────────────────────────────────────────────────────
xalgo:
	$(PYTHON) scripts/check_xalgo.py

# ─────────────────────────────────────────────────────────────────────────────
# attack — run the bad actor dispute bomber (demo moment)
# ─────────────────────────────────────────────────────────────────────────────
attack:
	@echo "\n==> Running bad actor demo...\n"
	agents/attacker/.venv/bin/python agents/attacker/dispute_bomber.py

# ─────────────────────────────────────────────────────────────────────────────
# clean — stop docker services
# ─────────────────────────────────────────────────────────────────────────────
clean:
	docker-compose down 2>/dev/null || true

# ─────────────────────────────────────────────────────────────────────────────
# help
# ─────────────────────────────────────────────────────────────────────────────
help:
	@echo ""
	@echo "  AgentID — Proof-of-Excellence Protocol"
	@echo ""
	@echo "  make install    Create all .venv environments + npm install"
	@echo "  make compile    Compile Algorand Python contract → TEAL + ARC artifacts"
	@echo "  make wallets    Generate and fund all testnet wallets"
	@echo "  make deploy     Deploy contract to Algorand testnet"
	@echo "  make seed       Seed all demo agents with realistic history"
	@echo "  make demo       Start middleware + seller + buyer via docker-compose"
	@echo "  make ui         Start React frontend on port 5173"
	@echo "  make test       Run all pytest test suites"
	@echo "  make verify     Check on-chain state before pitch"
	@echo "  make xalgo      Check xALGO stake status"
	@echo "  make attack     Run bad actor dispute bomber (demo moment)"
	@echo "  make clean      Stop docker services"
	@echo ""
	@echo "  Pre-pitch order: make install → make compile → make wallets"
	@echo "                   → make deploy → make seed → make verify"
	@echo "  Demo order:      make demo (terminal 1) → make ui (terminal 2)"
	@echo ""
