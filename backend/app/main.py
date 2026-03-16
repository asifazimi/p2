from fastapi import FastAPI

from .api.routes import router as api_router


app = FastAPI(
  title="Text Summarization API",
  version="1.0.0",
)


app.include_router(api_router)

