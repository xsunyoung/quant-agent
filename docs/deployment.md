# Deployment

## Local development

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e ".[dev,agent]"
pytest
streamlit run app/dashboard.py
```

## Optional data and AI integrations

- International symbols: yfinance is installed by default.
- Mainland China A-shares: `pip install -e ".[china-data]"`, choose AKShare in the dashboard, and enter A-share codes plus a same-market benchmark.
- Local LLM: install Ollama, run `ollama pull qwen2.5:7b`, start the service, then enable Local AI in the dashboard. The default endpoint is `http://localhost:11434`.

Ollama is optional. The backtest and deterministic report run without it. When deployed remotely, localhost refers to the application host, not the end user's device. Use a private reachable endpoint; never expose an unauthenticated Ollama API to the public internet.

## Docker

```bash
docker compose up --build
```

Open http://localhost:8501.

For a local Ollama service in the Compose network:

```bash
docker compose --profile local-ai up --build
docker compose exec ollama ollama pull qwen2.5:7b
```

The application container uses `OLLAMA_BASE_URL=http://ollama:11434`. The Ollama service has persistent model storage in a named volume. Keep this service on a trusted network.

## Streamlit Community Cloud

1. Connect GitHub repository `xsunyoung/quant-agent`.
2. Select branch `main` and main file `app/dashboard.py`.
3. Use Python 3.11.
4. Install default dependencies from the repository.
5. Deploy and verify that the chosen market-data provider is reachable.

Community Cloud does not share the user's local Ollama process. Leave Local AI disabled unless a secured, reachable Ollama endpoint is configured. For commercial use, review data-provider licensing and use a licensed market-data source.

## Production hardening before public launch

- Add authentication and per-user rate limits if the app is not private.
- Use a licensed market-data provider with documented SLAs.
- Store credentials in the hosting platform's secret manager.
- Pin and scan dependencies; use a non-root container user and image digest pinning.
- Add structured logs, monitoring, error reporting and resource limits.
- Configure HTTPS, reverse proxy and network restrictions.
- Run end-to-end tests against fixed, versioned datasets.
- Complete browser QA and a security review.

## Versioned container publishing

Pushing a Git tag matching `v*` triggers `.github/workflows/docker.yml`, which builds and publishes the container to GitHub Container Registry (GHCR) using the repository's GitHub Actions token. After a release tag is pushed, the image is published as:

- `ghcr.io/xsunyoung/quant-agent:<tag>`
- `ghcr.io/xsunyoung/quant-agent:latest`

The package visibility may need to be changed to public in GitHub Packages if the image should be pulled without authentication.
