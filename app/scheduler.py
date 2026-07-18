import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler

logger = logging.getLogger(__name__)


class SchedulerService:
    def __init__(self, on_tick) -> None:
        self.scheduler = AsyncIOScheduler()
        self.on_tick = on_tick

    def start(self) -> None:
        self.scheduler.add_job(self._run, "interval", minutes=15, id="news-collector")
        self.scheduler.start()
        logger.info("Scheduler started")

    async def _run(self) -> None:
        try:
            await self.on_tick()
        except Exception as exc:  # pragma: no cover - defensive path
            logger.exception("Scheduler tick failed: %s", exc)

    def shutdown(self) -> None:
        self.scheduler.shutdown(wait=False)
