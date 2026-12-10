import asyncio
import time

async def get_task_data():
    await asyncio.sleep(1)
    return "任务数据获取成功"

async def get_learning_advice():
    await asyncio.sleep(3)
    return "AI学习建议生成成功"

async def get_learning_resources():
    await asyncio.sleep(2)
    return "学习资源获取成功"

async def main():
    start = time.perf_counter()
    result = await asyncio.gather(
        get_task_data(),
        get_learning_advice(),
        get_learning_resources()

    )
    print(result)

    print(
        f"总耗时：{time.perf_counter() - start:.2f} 秒"
    )

asyncio.run(main())