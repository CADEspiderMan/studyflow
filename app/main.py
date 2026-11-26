from fastapi import FastAPI
from app.router import router as task_router

from fastapi import Request
from fastapi.responses import JSONResponse
from app.exceptions import TaskNotFoundError , UserAlreadyExistsError , InvalidCredentialsError

from app.auth_router import router as auth_router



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

@app.exception_handler(InvalidCredentialsError)

async def invalid_credentials_handler(
    request: Request,
    exc: InvalidCredentialsError,
):
    return JSONResponse(
        status_code=401,
        content={"detail": "邮箱或密码错误"},
        headers={"WWW-Authenticate": "Bearer"}, #服务器使用 Bearer 令牌进行身份认证
    )