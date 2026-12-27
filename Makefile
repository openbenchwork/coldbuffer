.PHONY: build-image gate test test-live lint experiment live

build-image:
	uv run coldbuffer build-image

test:
	uv run pytest -m "not live" -q

test-live:
	uv run pytest -m live -q

lint:
	uv run ruff check .

experiment:
	uv run python experiments/run_all.py --runtime .runtime/full --out-reports reports
	uv run python experiments/manifest_fixtures.py
	uv run python experiments/build_atlas.py

gate:
	uv run python experiments/check_gate.py

live:
	uv run python experiments/live_smoke.py --runtime .runtime/ci_live --workers 4
