from fastapi import FastAPI
from app.router import router as task_router
app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/health")
async def health():
    return {"status": "OK"}

app.include_router(task_router)