from fastapi import FastAPI
from app.router import router as task_router

from fastapi import Request
from fastapi.responses import JSONResponse

import logging
from app.logging_config import setup_logging
from app.exceptions import TaskNotFoundError , UserAlreadyExistsError
from app.auth_router import router as auth_router


setup_logging()
logger = logging.getLogger(__name__)
app = FastAPI()
app.include_router(auth_router)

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

@app.exception_handler(UserAlreadyExistsError)
async def user_already_exists_handler(
    request : Request,
    exc : UserAlreadyExistsError,
):
    return JSONResponse(
        status_code = 409,
        content = {"detail" : "邮箱已被注册"}
    )

