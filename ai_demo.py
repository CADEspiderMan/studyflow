import asyncio
import json

from app.clients.ai_client import AIClient
from app.core.config import settings
from app.services.ai_service import AIService
from app.database import SessionLocal
from app.schemas import StudyPlanTask

async def main():
    ai_client = AIClient(
        api_key=settings.ai_api_key,
        base_url=settings.ai_base_url,
        model=settings.ai_model
    )

    ai_service = AIService(ai_client)

    content = """
      {
        "day": 1,
        "title": "学习FastAPI",
        "description": "完成接口开发",
        "estimated_minutes": 90,
        "priority": "high"
        }  
    """

    data = json.loads(content)

    task = StudyPlanTask.model_validate(data)

    print(task.title)

    print(task.model_dump())
    with SessionLocal() as db:
        user_id = 1

        summary = ai_service.build_study_summary(
            db=db,
            user_id=user_id
        )

        print("学习统计数据：")

        print(json.dumps(
            summary,
            ensure_ascii=False,
            indent=2
        ))

        report = await ai_service.generate_study_report(
            db=db,
            user_id=user_id
        )

        print("\nAI学习分析报告：")
        print(report)


if __name__ == "__main__":
    asyncio.run(main())


# AIService
#     ↓
# Repository 查询指定用户数据
#     ↓
# Python 整理数据并计算完成率
#     ↓
# json.dumps() 序列化
#     ↓
# 构建 System Prompt 和 User Prompt
#     ↓
# AIClient 发送异步 HTTP 请求
#     ↓
# DeepSeek 生成分析报告
#     ↓
# AIClient 解析并校验响应
#     ↓
# AIService 返回报告