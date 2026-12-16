import asyncio

from app.clients.ai_client import AIClient
from app.core.config import settings
from app.services.ai_service import AIService


async def main():
    ai_client = AIClient(
        api_key=settings.ai_api_key,
        base_url=settings.ai_base_url,
        model=settings.ai_model
    )

    ai_service = AIService(ai_client)

    plan = await ai_service.generate_study_plan(
        goal = "Python AI 应用开发",
        current_level = "掌握Python、FastAPI、SQL和大模型API的接入",
        daily_hours= 2,
        days = 7
    )
    
    print(plan)


if __name__ == "__main__":
    asyncio.run(main())
