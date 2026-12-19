import httpx
from app.exceptions import *

class AIClient:
    def __init__(
        self,
        api_key : str,
        base_url : str,
        model : str,
        transport : httpx.AsyncBaseTransport | None = None
    ):
        if not api_key:
            raise AIConfigError("未配置 AI API Key")

        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.transport = transport
    async def chat(
            self,
            system_prompt : str,
            user_prompt : str,
            max_tokens : int = 500,
            json_mode : bool = False
    ) -> str:
        
        headers = {
            "Authorization": f"Bearer {self.api_key}"

        }

        data = {
            "model" : self.model,
            "messages" : [
                {
                    "role" : "system",
                    "content" : system_prompt
                },
                {
                    "role" : "user",
                    "content" : user_prompt

                }
            ],
            "thinking" : {"type" : "disabled"},
            "max_tokens" : max_tokens
        }

        if json_mode:
            data["response_format"] = {
                 "type" : "json_object"
            }
        try:
            async with httpx.AsyncClient(
                 timeout = 60.0,
                 transport = self.transport
                 ) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers = headers,
                    json = data
                )

                response.raise_for_status()
            
        except httpx.TimeoutException as e:
                raise AITimeoutError("AI请求超时") from e

        except httpx.HTTPStatusError as e:
                raise AIRequestError("AI 服务返回异常状态码") from e

        except httpx.RequestError as e:
                raise AIRequestError("无法连接 AI 服务") from e

        try:
            result = response.json()

            choice = result["choices"][0]
            content = choice["message"]["content"]
            finish_reason = choice["finish_reason"]

        except (ValueError , KeyError , IndexError , TypeError) as e:
             raise AIResponseError("AI响应数据格式异常") from e

        if finish_reason == "length":
             raise AITruncatedError("AI生成的内容被截断")
        
        if not isinstance(content , str) or not content.strip():
             raise AIResponseError("AI 返回的文本无效")

        return content

