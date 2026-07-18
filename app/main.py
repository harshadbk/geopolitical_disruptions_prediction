import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import router
from app.scheduler import SchedulerService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.scheduler = SchedulerService(on_tick=run_pipeline)
    app.state.scheduler.start()
    logger.info("Application startup complete")
    yield
    app.state.scheduler.shutdown()
    logger.info("Application shutdown complete")


app = FastAPI(title="Geopolitical Risk Intelligence Agent", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


async def run_pipeline() -> None:
    from app.routes import news_service, llm_service, embedding_service, vector_service

    articles = await news_service.fetch_latest_news()
    logger.info("News fetched: %s", len(articles))
    for article in articles:
        text = " ".join([article.get("title", ""), article.get("description", ""), article.get("content", "")])
        if not text.strip():
            continue
        if "oil" not in text.lower() and "energy" not in text.lower() and "opec" not in text.lower() and "shipping" not in text.lower():
            continue
        analysis = await llm_service.analyze_article(article)
        seriousness = generate_seriousness_score(article)
        predictions = build_predictions(analysis, seriousness, article_text=" ".join([article.get("title", ""), article.get("description", ""), article.get("content", "")]))
        article["analysis"] = analysis
        article["seriousness"] = seriousness
        article["predictions"] = predictions
        article["embedding"] = embedding_service.embed_text(text)
        await vector_service.store_article(article)
        logger.info("LLM completed and stored: %s", article.get("title"))


from app.services.scoring_service import build_predictions, generate_seriousness_score
