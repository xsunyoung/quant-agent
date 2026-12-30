# Deployment

## Local
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app/dashboard.py
```

## Streamlit Community Cloud
1. Connect the GitHub repository `xsunyoung/quant-agent`.
2. Select branch `main` and main file `app/dashboard.py`.
3. Use Python 3.11.
4. Deploy. No API key is required for the deterministic research MVP.
5. Confirm the app can retrieve market data from the selected provider.

The application currently uses yfinance for prototype market data. Provider availability and terms may change. For commercial use, replace it with a licensed market-data provider. Do not add secrets to source control.
