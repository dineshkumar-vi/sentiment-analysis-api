import asyncio
import sys
import subprocess



import uvicorn
from dotenv import load_dotenv
from fastapi.middleware.wsgi import WSGIMiddleware

from LanguageModels import bootstrap
from Controller import app as fastapi_app

load_dotenv()

# Export FastAPI app
app = fastapi_app


if __name__ == "__main__":
    uvicorn.run("fnma_code_app:app", host=bootstrap.HOST, port=bootstrap.PORT, reload=bootstrap.is_dev())

