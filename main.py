from fastapi import FastAPI
from routers.categories import router as categories_router
from routers.products import router as products_router

app = FastAPI(title="Categories & Products Microservice", version="1.0")

app.include_router(categories_router)
app.include_router(products_router)

@app.get("/health")
def health():
    return {"status": "ok"}