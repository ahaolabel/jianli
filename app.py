from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from pydantic_settings import BaseSettings
import httpx
import os
from dotenv import load_dotenv
import asyncio

# 加载环境变量
load_dotenv()

# 配置类
class Settings(BaseSettings):
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_api_url: str = "https://api.deepseek.com/v1/chat/completions"

settings = Settings()

# 应用实例
app = FastAPI(
    title="简历优化系统",
    description="分析简历与职位描述的匹配情况，提供优化建议并生成优化后的简历",
    version="1.0.0"
)

# 请求模型
class ResumeAnalysisRequest(BaseModel):
    resume_content: str
    job_description: str

class ResumeOptimizationRequest(BaseModel):
    resume_content: str
    job_description: str
    analysis_result: dict

# 响应模型
class AnalysisResponse(BaseModel):
    matching_highlights: list[str]
    key_gaps: list[str]
    optimization_suggestions: list[str]

class OptimizationResponse(BaseModel):
    optimized_resume: str

# 根路径
@app.get("/")
def read_root():
    return {"message": "欢迎使用简历优化系统API"}

# 分析简历与JD匹配情况
@app.post("/api/analyze-resume", response_model=AnalysisResponse)
async def analyze_resume(request: ResumeAnalysisRequest):
    try:
        # 构建提示词
        prompt = f"""请分析以下简历与职位描述的匹配情况：

简历内容：
{request.resume_content}

职位描述：
{request.job_description}

请从以下三个方面进行分析：
1. 匹配亮点：简历中与职位描述匹配的部分
2. 主要缺口：简历中与职位描述不匹配或缺失的部分
3. 具体优化建议：针对缺口提出具体的优化建议

请以JSON格式输出分析结果，包含三个字段：matching_highlights、key_gaps、optimization_suggestions，每个字段都是字符串数组。"""

        # 调用DeepSeek API
        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.deepseek_api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.deepseek_api_key}"
                },
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是一个专业的简历分析专家，擅长分析简历与职位描述的匹配情况，并提供具体的优化建议。"
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1000
                }
            )

        # 检查响应状态
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"DeepSeek API调用失败: {response.text}")

        # 解析响应
        response_data = response.json()
        analysis_content = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")

        if not analysis_content:
            raise HTTPException(status_code=500, detail="分析简历失败，请重试")

        # 尝试解析JSON响应
        import json
        try:
            analysis_result = json.loads(analysis_content)
            return AnalysisResponse(
                matching_highlights=analysis_result.get("matching_highlights", []),
                key_gaps=analysis_result.get("key_gaps", []),
                optimization_suggestions=analysis_result.get("optimization_suggestions", [])
            )
        except json.JSONDecodeError:
            # 如果返回的不是JSON格式，提取关键信息
            lines = analysis_content.split('\n')
            matching_highlights = []
            key_gaps = []
            optimization_suggestions = []
            current_section = None

            for line in lines:
                line = line.strip()
                if "匹配亮点" in line or "matching_highlights" in line:
                    current_section = "highlights"
                elif "主要缺口" in line or "key_gaps" in line:
                    current_section = "gaps"
                elif "优化建议" in line or "optimization_suggestions" in line:
                    current_section = "suggestions"
                elif line and current_section:
                    if line.startswith('-'):
                        line = line[1:].strip()
                    if current_section == "highlights":
                        matching_highlights.append(line)
                    elif current_section == "gaps":
                        key_gaps.append(line)
                    elif current_section == "suggestions":
                        optimization_suggestions.append(line)

            return AnalysisResponse(
                matching_highlights=matching_highlights,
                key_gaps=key_gaps,
                optimization_suggestions=optimization_suggestions
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

# 生成优化后的简历
@app.post("/api/optimize-resume", response_model=OptimizationResponse)
async def optimize_resume(request: ResumeOptimizationRequest):
    try:
        # 构建提示词
        prompt = f"""请根据以下信息生成一份优化后的简历：

原始简历：
{request.resume_content}

职位描述：
{request.job_description}

分析结果：
匹配亮点：{', '.join(request.analysis_result.get('matching_highlights', []))}
主要缺口：{', '.join(request.analysis_result.get('key_gaps', []))}
优化建议：{', '.join(request.analysis_result.get('optimization_suggestions', []))}

请根据分析结果，生成一份针对该职位的优化后的简历，突出与职位匹配的部分，弥补缺口，并体现优化建议。"""

        # 调用DeepSeek API
        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.deepseek_api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.deepseek_api_key}"
                },
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是一个专业的简历优化专家，擅长根据职位描述和分析结果生成针对性的优化简历。"
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1500
                }
            )

        # 检查响应状态
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"DeepSeek API调用失败: {response.text}")

        # 解析响应
        response_data = response.json()
        optimized_resume = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")

        if not optimized_resume:
            raise HTTPException(status_code=500, detail="生成优化简历失败，请重试")

        return OptimizationResponse(optimized_resume=optimized_resume)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

# 健康检查端点
@app.get("/health")
def health_check():
    return {"status": "healthy"}
