from __future__ import annotations

from datetime import timezone

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from financial_agent_demo.config import AgentSettings
from financial_agent_demo.pipeline import PipelineController


SETTINGS = AgentSettings.from_env()

st.set_page_config(
    page_title="Multimodal Financial Forecasting Agent",
    layout="wide",
)


def ensure_controller() -> PipelineController:
    controller = st.session_state.get("financial_controller")
    if controller is None:
        controller = PipelineController(SETTINGS)
        controller.start()
        st.session_state["financial_controller"] = controller
    return controller


def build_price_chart(price_history: list[dict[str, object]]) -> go.Figure:
    frame = pd.DataFrame(price_history)
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=frame["timestamp"],
            y=frame["price"],
            mode="lines+markers",
            line={"color": "#1f77b4", "width": 3},
            marker={"size": 6},
            name=SETTINGS.ticker,
        )
    )
    figure.update_layout(
        title=f"{SETTINGS.ticker} live price stream",
        template="plotly_white",
        margin={"l": 20, "r": 20, "t": 50, "b": 20},
        xaxis_title="Timestamp",
        yaxis_title="Price (USD)",
        height=380,
    )
    return figure


def build_sentiment_gauge(score: float, label: str) -> go.Figure:
    gauge_color = "#2ca02c" if label == "positive" else "#d62728" if label == "negative" else "#7f7f7f"
    figure = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "", "font": {"size": 26}},
            title={"text": f"Sentiment: {label.title()}"},
            gauge={
                "axis": {"range": [-1, 1]},
                "bar": {"color": gauge_color},
                "steps": [
                    {"range": [-1, -0.15], "color": "#f8d7da"},
                    {"range": [-0.15, 0.15], "color": "#e9ecef"},
                    {"range": [0.15, 1], "color": "#d4edda"},
                ],
            },
        )
    )
    figure.update_layout(margin={"l": 20, "r": 20, "t": 60, "b": 20}, height=320)
    return figure


controller = ensure_controller()

st.title("Multimodal Financial Forecasting Agent")
st.caption(
    "A single-folder async Python demo that streams price data, scores headlines with FinBERT, "
    "engineers technical indicators, and asks a lightweight LangChain analyst for a 2-sentence outlook."
)

with st.sidebar:
    st.subheader("Runtime")
    st.write(f"Ticker: `{SETTINGS.ticker}`")
    st.write(f"News query: `{SETTINGS.news_query}`")
    st.write(f"Stream cadence: `{SETTINGS.stream_interval_seconds}s`")
    st.write(f"Dashboard refresh: `{SETTINGS.dashboard_refresh_seconds}s`")
    st.write(
        "Optional keys:"
        f"\n- `NEWSAPI_KEY`: {'set' if SETTINGS.news_api_key else 'not set'}"
        f"\n- `OPENAI_API_KEY`: {'set' if SETTINGS.openai_api_key else 'not set'}"
    )
    st.info(
        "No `NEWSAPI_KEY` uses mock headlines. No `OPENAI_API_KEY` uses a deterministic fallback outlook."
    )


@st.fragment(run_every=f"{SETTINGS.dashboard_refresh_seconds}s")
def render_dashboard() -> None:
    snapshot = controller.state.read()
    latest = snapshot["latest"]
    last_error = snapshot["last_error"]
    history = snapshot["history"]
    last_update = snapshot["last_update"]

    if latest is None:
        st.info("Pipeline is warming up. FinBERT and the first market pull can take a moment.")
        if last_error:
            st.warning(f"Latest pipeline error: {last_error}")
        return

    price_history = [
        {"timestamp": item.price_tick.timestamp, "price": item.price_tick.price}
        for item in history
    ]

    chart_col, sentiment_col = st.columns([2, 1])
    with chart_col:
        st.plotly_chart(build_price_chart(price_history), use_container_width=True)
    with sentiment_col:
        st.plotly_chart(
            build_sentiment_gauge(latest.sentiment.score, latest.sentiment.label),
            use_container_width=True,
        )
        st.metric("Latest price", f"${latest.price_tick.price:,.2f}")
        ma_value = "warming up" if latest.technicals.moving_average is None else f"{latest.technicals.moving_average:,.2f}"
        rsi_value = "warming up" if latest.technicals.rsi is None else f"{latest.technicals.rsi:,.2f}"
        st.metric("Moving average", ma_value)
        st.metric("RSI", rsi_value)

    left_col, right_col = st.columns([3, 2])
    with left_col:
        st.subheader("Financial Analyst Agent")
        st.write(latest.outlook)
        updated_text = (
            last_update.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            if last_update is not None
            else "not available"
        )
        st.caption(f"Last pipeline update: {updated_text}")
    with right_col:
        st.subheader("Latest headlines")
        for headline in latest.headlines:
            st.write(f"- {headline}")

    if last_error:
        st.warning(f"Latest pipeline error: {last_error}")


render_dashboard()
