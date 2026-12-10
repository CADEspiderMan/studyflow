import asyncio
import httpx

async def create_external_task(client , title : str):
    url = "https://jsonplaceholder.typicode.com/todos"

    payload = {
        "title" : title,
        "completed" : False,
        "userId" : 1
    }

    try:
        response = await client.post(url , json = payload)

        response.raise_for_status()

        print(response.status_code)

        return response.json()

    except httpx.TimeoutException:
        print("请求超时")
        return None

    except httpx.HTTPStatusError as e:
        print(f"HTTP状态错误 {e.response.status_code}")
        return None

    except httpx.RequestError as e:
        print(f"请求错误 {e}")
        return None

async def main():
    async with httpx.AsyncClient(timeout = 10.0) as client:
        result = await create_external_task(
            client,
            "学习Python异步编程"
        )

        print(result)
asyncio.run(main())