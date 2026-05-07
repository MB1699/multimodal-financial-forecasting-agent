# Multimodal Financial Forecasting Agent

A modular Streamlit project that combines live market prices, FinBERT sentiment analysis, rolling technical indicators, and a lightweight analyst agent to generate a short market outlook for a portfolio ticker.

## Features

- Async market stream using `yfinance` plus NewsAPI or mock headlines
- FinBERT sentiment scoring for incoming headlines
- Rolling Moving Average and RSI feature engineering
- LangChain-based financial analyst agent with fallback summary logic
- Live Streamlit dashboard with price chart, sentiment gauge, and agent outlook

## Project Structure

- `app.py`: Streamlit dashboard entry point
- `financial_agent_demo/data_stream.py`: price and headline ingestion
- `financial_agent_demo/sentiment.py`: FinBERT-based NLP sentiment analysis
- `financial_agent_demo/features.py`: technical indicators
- `financial_agent_demo/analyst.py`: 2-sentence analyst agent
- `financial_agent_demo/pipeline.py`: async orchestration and shared state

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m streamlit run app.py
```

## Optional Environment Variables

```powershell
$env:FIN_TICKER="AAPL"
$env:FIN_COMPANY_NAME="Apple"
$env:FIN_NEWS_QUERY="Apple stock"
$env:NEWSAPI_KEY="your_newsapi_key"
$env:OPENAI_API_KEY="your_openai_key"
$env:OPENAI_MODEL="gpt-4.1-mini"
```

If `NEWSAPI_KEY` is missing or invalid, the app falls back to mock headlines.
If `OPENAI_API_KEY` is missing or invalid, the app falls back to a deterministic 2-sentence outlook.
