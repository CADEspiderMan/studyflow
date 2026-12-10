import asyncio
import httpx
import time

async def fetch_task(client , task_id):
    url = f"https://jsonplaceholder.typicode.com/todos/{task_id}"

    response = await client.get(url)

    response.raise_for_status()
    return response.json()

async def main():
    start = time.perf_counter()
    async with httpx.AsyncClient(timeout = 10.0) as client:

        results = await asyncio.gather(
            fetch_task(client , 1),
            fetch_task(client , 999999999),
            fetch_task(client , 3)
        )

    for task in results:
        print(task)

    print(f"总耗时：{time.perf_counter() - start:.2f}秒")


asyncio.run(main())