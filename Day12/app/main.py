from fastapi import FastAPI

from app.routers import product_router

app = FastAPI(
    title="Python Learning API",
    version="1.0.0"
)

app.include_router(product_router.router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Python FastAPI Clean Architecture"
    }