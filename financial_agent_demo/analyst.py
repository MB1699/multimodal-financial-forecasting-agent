from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from financial_agent_demo.config import AgentSettings
from financial_agent_demo.models import SentimentResult, TechnicalIndicators


class FinancialAnalystAgent:
    """Produces a concise market outlook using LangChain when an API key is available."""

    def __init__(self, settings: AgentSettings) -> None:
        self.settings = settings
        self.chain = None
        if settings.openai_api_key:
            llm = ChatOpenAI(
                model=settings.openai_model,
                api_key=settings.openai_api_key,
                temperature=0.2,
            )
            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        "You are a careful financial analyst. Write exactly two sentences, stay concise, "
                        "and avoid giving direct financial advice.",
                    ),
                    (
                        "human",
                        "Ticker: {ticker}\n"
                        "Company: {company_name}\n"
                        "Latest price: {price:.2f}\n"
                        "Sentiment label: {sentiment_label}\n"
                        "Sentiment score: {sentiment_score:.3f}\n"
                        "Moving average: {moving_average}\n"
                        "RSI: {rsi}\n"
                        "Summarize the near-term market outlook.",
                    ),
                ]
            )
            self.chain = prompt | llm

    async def write_outlook(
        self,
        ticker: str,
        company_name: str,
        latest_price: float,
        sentiment: SentimentResult,
        technicals: TechnicalIndicators,
    ) -> str:
        if self.chain is None:
            return self._fallback_outlook(ticker, sentiment, technicals)

        moving_average = "warming up" if technicals.moving_average is None else f"{technicals.moving_average:.2f}"
        rsi = "warming up" if technicals.rsi is None else f"{technicals.rsi:.2f}"

        try:
            response = await self.chain.ainvoke(
                {
                    "ticker": ticker,
                    "company_name": company_name,
                    "price": latest_price,
                    "sentiment_label": sentiment.label,
                    "sentiment_score": sentiment.score,
                    "moving_average": moving_average,
                    "rsi": rsi,
                }
            )
            return str(response.content).strip()
        except Exception:
            return self._fallback_outlook(ticker, sentiment, technicals)

    def _fallback_outlook(
        self,
        ticker: str,
        sentiment: SentimentResult,
        technicals: TechnicalIndicators,
    ) -> str:
        ma_text = (
            "the moving average is still warming up"
            if technicals.moving_average is None
            else f"the moving average sits near {technicals.moving_average:.2f}"
        )
        rsi_text = "RSI is still warming up" if technicals.rsi is None else f"RSI is {technicals.rsi:.1f}"
        return (
            f"{ticker} sentiment is {sentiment.label} with an aggregate score of {sentiment.score:.2f}, while {ma_text}. "
            f"{rsi_text}, so the near-term tone looks {'constructive' if sentiment.score >= 0 else 'cautious'} until the next stream update."
        )
