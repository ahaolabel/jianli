from fastapi import APIRouter, HTTPException
from app.schemas import ResumeAnalysisRequest, ResumeOptimizationRequest, AnalysisResponse, OptimizationResponse
from app.services import resume_service

# 创建路由器
router = APIRouter()

@router.post("/analyze-resume", response_model=AnalysisResponse)
async def analyze_resume(request: ResumeAnalysisRequest):
    """分析简历与职位描述的匹配情况"""
    try:
        result = await resume_service.analyze_resume(
            resume_content=request.resume_content,
            job_description=request.job_description
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析简历失败: {str(e)}")

@router.post("/optimize-resume", response_model=OptimizationResponse)
async def optimize_resume(request: ResumeOptimizationRequest):
    """生成优化后的简历"""
    try:
        result = await resume_service.optimize_resume(
            resume_content=request.resume_content,
            job_description=request.job_description,
            analysis_result=request.analysis_result
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成优化简历失败: {str(e)}")
