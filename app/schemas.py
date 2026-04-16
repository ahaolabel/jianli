from pydantic import BaseModel
from typing import List, Dict, Any, Optional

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

class TemplateRequest(BaseModel):
    """简历模板请求模型"""
    template_type: str
    personal_info: Dict[str, str]
    education: List[Dict[str, str]]
    work_experience: List[Dict[str, str]]
    skills: List[str]
    projects: Optional[List[Dict[str, str]]] = None

class TemplateResponse(BaseModel):
    """简历模板响应模型"""
    template_resume: str

class TemplateListResponse(BaseModel):
    """模板列表响应模型"""
    templates: List[Dict[str, str]]

class ScoreRequest(BaseModel):
    """简历评分请求模型"""
    resume_content: str
    job_description: str

class ScoreResponse(BaseModel):
    """简历评分响应模型"""
    total_score: int
    scores: Dict[str, int]
    feedback: List[str]

class KeywordRequest(BaseModel):
    """关键词提取请求模型"""
    text: str
    top_n: int = 10

class KeywordResponse(BaseModel):
    """关键词提取响应模型"""
    keywords: List[str]
    scores: List[float]

class SkillMatchRequest(BaseModel):
    """技能匹配度分析请求模型"""
    resume_skills: List[str]
    job_skills: List[str]

class SkillMatchResponse(BaseModel):
    """技能匹配度分析响应模型"""
    match_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    recommended_skills: List[str]
