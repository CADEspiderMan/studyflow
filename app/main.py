from fastapi import FastAPI
from app.router import router as task_router

from fastapi import Request
from fastapi.responses import JSONResponse
from app.exceptions import TaskNotFoundError

app = FastAPI()

@app.exception_handler(TaskNotFoundError)
async def task_not_found_handler(
    request : Request,
    exc : TaskNotFoundError,
):
    return JSONResponse(
        status_code = 404,
        content = {"detail" : "任务不存在"}

    )
@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/health")
async def health():
    return {"status": "OK"}

app.include_router(task_router)