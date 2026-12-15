import asyncio

from app.clients.ai_client import AIClient
from app.core.config import settings


async def main():
    ai_client = AIClient(
        api_key=settings.ai_api_key,
        base_url=settings.ai_base_url,
        model=settings.ai_model
    )

    result = await ai_client.chat(
        system_prompt="你是一名专业的学习分析师",
        user_prompt="我今天学习了Python大模型API接入，请总结我的学习成果"
    )

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
