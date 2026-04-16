from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pydantic_settings import BaseSettings
import httpx
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置类
class Settings(BaseSettings):
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_api_url: str = "https://api.deepseek.com/v1/chat/completions"

settings = Settings()

# 应用实例
app = FastAPI(
    title="个人简历生成器",
    description="根据用户输入的信息生成专业的个人简历",
    version="1.0.0"
)

# 请求模型
class ResumeRequest(BaseModel):
    name: str
    email: str
    phone: str
    education: list[dict]
    experience: list[dict]
    skills: list[str]
    objective: str = ""

# 响应模型
class ResumeResponse(BaseModel):
    resume: str

# 根路径
@app.get("/")
def read_root():
    return {"message": "欢迎使用个人简历生成器API"}

# 生成简历端点
@app.post("/api/generate-resume", response_model=ResumeResponse)
async def generate_resume(request: ResumeRequest):
    try:
        # 构建提示词
        education_str = "\n".join([f"- {edu.get('institution')}, {edu.get('degree')}, {edu.get('years')}" for edu in request.education])
        experience_str = "\n".join([f"- {exp.get('company')}, {exp.get('position')}, {exp.get('years')}\n  职责：{exp.get('description')}" for exp in request.experience])
        skills_str = "\n".join([f"- {skill}" for skill in request.skills])
        
        prompt = f"""请根据以下信息生成一份专业的个人简历：

姓名：{request.name}
邮箱：{request.email}
电话：{request.phone}

教育背景：
{education_str}

工作经验：
{experience_str}

技能：
{skills_str}

求职目标：{request.objective}

请生成一份格式清晰、专业的简历，包括个人信息、教育背景、工作经验、技能和求职目标等部分。"""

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
                            "content": "你是一个专业的简历撰写专家，擅长根据用户提供的信息生成格式清晰、专业的个人简历。"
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
        resume = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")

        if not resume:
            raise HTTPException(status_code=500, detail="生成简历失败，请重试")

        return ResumeResponse(resume=resume)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

# 健康检查端点
@app.get("/health")
def health_check():
    return {"status": "healthy"}
