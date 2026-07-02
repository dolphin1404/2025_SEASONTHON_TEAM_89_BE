import os
import uvicorn
import asyncio
from fastapi import FastAPI
from contextlib import asynccontextmanager
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from app import WEB_HOST, WEB_PORT, LOGGER
from app.api import routers
from app.services.check_fraud import start_processing

# 온디바이스 모델 정적 서빙 디렉터리 — 없으면 <repo>/model 로 기본 설정.
# 운영 시 MODEL_DIR(예: /model)로 지정하고, 그 디렉터리에 SSH(scp)로 모델 번들을 올린다.
# 안드로이드 앱은 https://wiheome.ajb.kr/model/<filename> 로 번들을 내려받는다.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.environ.get("MODEL_DIR", os.path.join(_REPO_ROOT, "model"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 시작 시 백그라운드 태스크 시작"""
    await start_processing()
    yield

app = FastAPI(
    title="9oormthon Keyboard Backend",
    description="API Server",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routers.router, prefix="/api")

# 정적 모델 서빙: /model/<filename> → MODEL_DIR/<filename>
# 디렉터리가 비어 있어도(또는 아직 없어도) 크래시하지 않도록 시작 시 생성한다.
os.makedirs(MODEL_DIR, exist_ok=True)
app.mount("/model", StaticFiles(directory=MODEL_DIR), name="model")
LOGGER.info("정적 모델 서빙 마운트: /model -> %s", MODEL_DIR)

if __name__ == "__main__":
    uvicorn.run(
        "app.__main__:app",
        host=WEB_HOST,
        port=WEB_PORT,
        reload=True
    )