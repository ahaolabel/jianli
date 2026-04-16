from fastapi import APIRouter, HTTPException
from app.schemas import ResumeAnalysisRequest, ResumeOptimizationRequest, AnalysisResponse, OptimizationResponse, TemplateRequest, TemplateResponse, TemplateListResponse, ScoreRequest, ScoreResponse, KeywordRequest, KeywordResponse, SkillMatchRequest, SkillMatchResponse
from app.services import analyze_resume, optimize_resume, get_template_list, generate_template_resume, score_resume, extract_keywords, analyze_skill_match

# 创建路由器
router = APIRouter()

@router.post("/analyze-resume", response_model=AnalysisResponse)
def analyze_resume_endpoint(request: ResumeAnalysisRequest):
    """分析简历与职位描述的匹配情况"""
    try:
        result = analyze_resume(
            resume_content=request.resume_content,
            job_description=request.job_description
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析简历失败: {str(e)}")

@router.post("/optimize-resume", response_model=OptimizationResponse)
def optimize_resume_endpoint(request: ResumeOptimizationRequest):
    """生成优化后的简历"""
    try:
        result = optimize_resume(
            resume_content=request.resume_content,
            job_description=request.job_description,
            analysis_result=request.analysis_result
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成优化简历失败: {str(e)}")

@router.get("/templates", response_model=TemplateListResponse)
def get_templates_endpoint():
    """获取可用的简历模板列表"""
    try:
        templates = get_template_list()
        return TemplateListResponse(templates=templates)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模板列表失败: {str(e)}")

@router.post("/generate-template", response_model=TemplateResponse)
def generate_template_endpoint(request: TemplateRequest):
    """根据模板生成简历"""
    try:
        result = generate_template_resume(
            template_type=request.template_type,
            personal_info=request.personal_info,
            education=request.education,
            work_experience=request.work_experience,
            skills=request.skills,
            projects=request.projects
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成模板简历失败: {str(e)}")

@router.post("/score-resume", response_model=ScoreResponse)
def score_resume_endpoint(request: ScoreRequest):
    """对简历进行评分"""
    try:
        result = score_resume(
            resume_content=request.resume_content,
            job_description=request.job_description
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"评分失败: {str(e)}")

@router.post("/extract-keywords", response_model=KeywordResponse)
def extract_keywords_endpoint(request: KeywordRequest):
    """提取文本中的关键词"""
    try:
        result = extract_keywords(
            text=request.text,
            top_n=request.top_n
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"提取关键词失败: {str(e)}")

@router.post("/analyze-skill-match", response_model=SkillMatchResponse)
def analyze_skill_match_endpoint(request: SkillMatchRequest):
    """分析技能匹配度"""
    try:
        result = analyze_skill_match(
            resume_skills=request.resume_skills,
            job_skills=request.job_skills
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析技能匹配度失败: {str(e)}")
