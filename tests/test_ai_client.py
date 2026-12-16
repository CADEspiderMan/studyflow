import asyncio
import httpx
import pytest

from app.clients.ai_client import AIClient
from app.exceptions import AITimeoutError, AIResponseError


def test_chat_success():

    def handler(request):
        return httpx.Response(
            status_code=200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": "模拟学习计划"
                        },
                        "finish_reason" : "stop"
                    }
                ]
            }
        )

    transport = httpx.MockTransport(handler)

    ai_client = AIClient(
        api_key="test-key",
        base_url="https://api.deepseek.com",
        model="deepseek-flash",
        transport=transport
    )

    result = asyncio.run(
        ai_client.chat(
            "你是一名学习导师",
            "制定学习计划"
        )
    )

    assert result == "模拟学习计划"

def test_chat_timeout():

    def handler(request):
        raise httpx.ReadTimeout("模拟请求失败" , request = request)

    transport  = httpx.MockTransport(handler)

    ai_client = AIClient(
        api_key = "test-key",
        base_url = "https://api.deepseek.com",
        model = "deepseek-flash",
        transport = transport

    )

    with pytest.raises(AITimeoutError):
        asyncio.run(
            ai_client.chat(
                "学习导师",
                "制定学习计划"
            )
        )

def test_chat_invalid_response():

    def hander(request):
        return httpx.Response(
            status_code = 200,
            json = {
                "choices" : []
            }
        )

    transport = httpx.MockTransport(hander)

    ai_client = AIClient(
        api_key = "test_key",
        base_url = "https://api.deepseek.com",
        model = "deepseek-flash",
        transport = transport
    )

    with pytest.raises(AIResponseError):
        asyncio.run(
            ai_client.chat(
                "学习导师",
                "制定学习计划"

            )
        )