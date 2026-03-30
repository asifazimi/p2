from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import router as api_router
from .models.model_loader import preload_models


app = FastAPI(
  title="Text Summarization API",
  version="1.0.0",
)

app.add_middleware(
  CORSMiddleware,
  allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)


app.include_router(api_router)


@app.on_event("startup")
async def startup_event() -> None:
  preload_models()

