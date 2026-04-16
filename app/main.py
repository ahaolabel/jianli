from fastapi import FastAPI
from app.config import settings
from app.routes import router as api_router

# 创建FastAPI应用实例
app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version
)

# 注册API路由
app.include_router(api_router, prefix="/api")

@app.get("/")
def read_root():
    """根路径，返回欢迎信息"""
    return {"message": f"欢迎使用{settings.app_name}API"}

@app.get("/health")
def health_check():
    """健康检查端点"""
    return {"status": "healthy"}
