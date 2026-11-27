from fastapi import FastAPI
from app.api.user_routes import router as user_router
from app.api.link_routes import router as link_router

app = FastAPI()

app.include_router(user_router)
app.include_router(link_router)

@app.get("/")
async def root():
    return {"message": "Hello from fastapi. This is a test message"}   