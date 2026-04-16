from pydantic import BaseModel
from typing import List, Dict, Any

class ResumeAnalysisRequest(BaseModel):
    """简历分析请求模型"""
    resume_content: str
    job_description: str

class ResumeOptimizationRequest(BaseModel):
    """简历优化请求模型"""
    resume_content: str
    job_description: str
    analysis_result: Dict[str, Any]

class AnalysisResponse(BaseModel):
    """简历分析响应模型"""
    matching_highlights: List[str]
    key_gaps: List[str]
    optimization_suggestions: List[str]

class OptimizationResponse(BaseModel):
    """简历优化响应模型"""
    optimized_resume: str
