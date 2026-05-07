# Multimodal Financial Forecasting Agent

This scaffold is intentionally split into small modules so you can explain the system end-to-end in an interview.

## Folder map

- `app.py`: Streamlit entry point and unified dashboard.
- `financial_agent_demo/data_stream.py`: Async-friendly live market polling helpers for yfinance and NewsAPI.
- `financial_agent_demo/sentiment.py`: FinBERT headline scoring with `transformers`.
- `financial_agent_demo/features.py`: Rolling moving average and RSI calculations.
- `financial_agent_demo/analyst.py`: LangChain-powered financial analyst agent with a fallback heuristic.
- `financial_agent_demo/pipeline.py`: Background async loop plus shared state for the dashboard.
- `financial_agent_demo/config.py`: Environment-driven settings.

## Environment variables

```powershell
$env:FIN_TICKER="AAPL"
$env:FIN_COMPANY_NAME="Apple"
$env:FIN_NEWS_QUERY="Apple stock"
$env:NEWSAPI_KEY="your_newsapi_key"
$env:OPENAI_API_KEY="your_openai_key"
$env:OPENAI_MODEL="gpt-4.1-mini"
```

If `NEWSAPI_KEY` is missing, the app uses mock headlines so the pipeline still runs.

If `OPENAI_API_KEY` is missing, the analyst falls back to a deterministic 2-sentence summary so the recruiter can still see the full architecture.

## Run locally

```powershell
pip install -r requirements.txt
streamlit run app.py
```

## How the flow works

1. `PipelineController` starts a background thread that runs one asyncio loop.
2. Every 30 seconds, the loop fetches the latest price and headlines concurrently.
3. FinBERT converts headlines into a single aggregate sentiment score.
4. The feature engineer updates rolling MA and RSI values from the new price tick.
5. The analyst agent turns sentiment plus technicals into a 2-sentence market outlook.
6. Streamlit auto-refreshes the dashboard fragment and renders the newest state.

