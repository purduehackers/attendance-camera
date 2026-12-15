# Run from the repository root. The relay embeds the dashboard at compile time.
.DEFAULT_GOAL := help
.NOTPARALLEL:
.PHONY: help setup setup-web demo build dashboard check test test-camera test-worker \
        test-gateway test-transport test-hardware check-assets

help:
	@echo "make setup      Install the locked Python, Bun and Rust dependencies"
	@echo "make demo       Start a synthetic camera at http://127.0.0.1:8000"
	@echo "make build      Build the dashboard and Rust binaries"
	@echo "make check      Run all checks, including both integration suites"
	@echo "make test-{camera,worker,gateway,transport,hardware}   Run one suite"

setup: setup-web
	uv sync --locked --inexact
	cargo fetch --locked

setup-web:
	bun install --frozen-lockfile --ignore-scripts

demo:
	uv run --locked attendance-server serve --demo

dashboard: setup-web
	bun run build

build: dashboard
	cargo build --locked --workspace --bins

test: check
check: test-camera test-worker test-gateway test-transport test-hardware

test-camera:
	python3 -m unittest discover -s apps/camera/tests -v
	bash -n apps/camera/install/install.sh
	bash -n scripts/camera-profile.sh

test-worker:
	uv run --locked pytest -q apps/worker/tests
	uv run --locked ruff check apps/worker apps/camera

test-gateway: dashboard
	bun run test
	bun run check
	bash -n deploy/server/stage-gateway.sh
	uv sync --locked --inexact
	DEMO_WORKER_BIN="$(CURDIR)/.venv/bin/attendance-server" uv run tests/integration/test_gateway.py

check-assets: dashboard
	git diff --exit-code -- apps/dashboard/built
	test -z "$$(git ls-files --others --exclude-standard apps/dashboard/built)"

test-transport:
	cargo fmt --all --check
	cargo clippy --locked --workspace --all-targets -- -D warnings
	cargo test --locked --workspace --all-targets
	cargo build --locked --workspace --bins
	uv run tests/integration/test_transport.py

test-hardware:
	python3 hardware/scripts/check_artifacts.py
