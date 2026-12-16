from app.clients.ai_client import AIClient
from app.exceptions import AIValidationError
class AIService:
    def __init__(self , ai_client : AIClient):
        self.ai_client = ai_client

    async def generate_study_plan(
            self,
            goal,
            current_level : str,
            daily_hours : float,
            days : int
    )-> str:

        system_prompt = """
        你是一名专业的学习规划导师。
        请根据用户的实际情况制定学习计划。
        每日包含知识学习、实践任务和预期结果。
        使用中文，按照天数分段输出
        """ 
        user_prompt = f""""
        学习目标: {goal},
        当前水平:{current_level},
        每日学习时间：{daily_hours},
        计划周期：{days}
        """ 

        if not goal.strip():
            raise AIValidationError("学习目标不能为空")

        if not current_level.strip():
            raise AIValidationError("当前学习水平不能为空")

        if not 0 < daily_hours < 12:
            raise AIValidationError("每日学习时间必须大于0且不超过12小时")

        if not 1 < days < 31:
            raise AIValidationError("计划周期必须在1到30天之间")

        max_tokens = min(800 + days * 250 , 6000)

        return await self.ai_client.chat(
            system_prompt = system_prompt,
            user_prompt = user_prompt,
            max_tokens = max_tokens
        )

    