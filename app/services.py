import requests
import json
import logging
from app.config import settings
from app.schemas import AnalysisResponse, OptimizationResponse, TemplateResponse, ScoreResponse, KeywordResponse, SkillMatchResponse
from typing import Dict, List

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_resume(resume_content: str, job_description: str) -> AnalysisResponse:
    """分析简历与职位描述的匹配情况"""
    try:
        logger.info("开始分析简历")
        
        # 限制输入长度，避免请求过大
        max_length = 1000
        if len(resume_content) > max_length:
            resume_content = resume_content[:max_length] + "..."
            logger.warning(f"简历内容过长，已截断至{max_length}字符")
        if len(job_description) > max_length:
            job_description = job_description[:max_length] + "..."
            logger.warning(f"职位描述过长，已截断至{max_length}字符")
        
        # 构建提示词
        prompt = f"""请分析以下简历与职位描述的匹配情况：

简历内容：
{resume_content}

职位描述：
{job_description}

请从以下三个方面进行分析：
1. 匹配亮点：简历中与职位描述匹配的部分
2. 主要缺口：简历中与职位描述不匹配或缺失的部分
3. 具体优化建议：针对缺口提出具体的优化建议

请以JSON格式输出分析结果，包含三个字段：matching_highlights、key_gaps、optimization_suggestions，每个字段都是字符串数组。"""

        logger.info(f"提示词长度: {len(prompt)}")

        # 调用DeepSeek API
        logger.info("调用DeepSeek API")
        logger.info(f"API URL: {settings.deepseek_api_url}")
        logger.info(f"API Key: {settings.deepseek_api_key[:5]}...{settings.deepseek_api_key[-5:]}")
        
        # 构建请求数据
        request_data = {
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
        
        logger.info(f"请求数据大小: {len(json.dumps(request_data))} 字节")
        
        try:
            # 发送请求
            logger.info("发送API请求...")
            response = requests.post(
                settings.deepseek_api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.deepseek_api_key}"
                },
                json=request_data,
                timeout=30
            )
            
            # 检查响应状态
            logger.info(f"API响应状态码: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"DeepSeek API调用失败: {response.text}")
                raise Exception(f"DeepSeek API调用失败: {response.text}")

            # 解析响应
            try:
                response_data = response.json()
                logger.info("成功解析API响应")
                logger.info(f"响应数据大小: {len(json.dumps(response_data))} 字节")
                
                analysis_content = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")
                logger.info(f"分析内容长度: {len(analysis_content)}")

                if not analysis_content:
                    logger.error("分析简历失败，返回内容为空")
                    raise Exception("分析简历失败，请重试")

                # 尝试解析JSON响应
                try:
                    # 去除可能的markdown代码块标记
                    analysis_content = analysis_content.strip()
                    if analysis_content.startswith('```json'):
                        analysis_content = analysis_content[7:]
                    if analysis_content.startswith('```'):
                        analysis_content = analysis_content[3:]
                    if analysis_content.endswith('```'):
                        analysis_content = analysis_content[:-3]
                    analysis_content = analysis_content.strip()
                    
                    logger.info(f"清理后的内容: {analysis_content[:100]}...")
                    
                    analysis_result = json.loads(analysis_content)
                    logger.info("成功解析JSON响应")
                    return AnalysisResponse(
                        matching_highlights=analysis_result.get("matching_highlights", []),
                        key_gaps=analysis_result.get("key_gaps", []),
                        optimization_suggestions=analysis_result.get("optimization_suggestions", [])
                    )
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON解析失败，使用备用解析方法: {str(e)}")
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

                    logger.info("使用备用解析方法成功")
                    return AnalysisResponse(
                        matching_highlights=matching_highlights,
                        key_gaps=key_gaps,
                        optimization_suggestions=optimization_suggestions
                    )
            except Exception as e:
                logger.error(f"解析API响应失败: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"调用DeepSeek API失败: {str(e)}")
            raise
    except Exception as e:
        logger.error(f"分析简历失败: {str(e)}")
        # 返回一个默认的响应，避免应用崩溃
        return AnalysisResponse(
            matching_highlights=["简历分析服务暂时不可用"],
            key_gaps=["无法连接到分析服务"],
            optimization_suggestions=["请稍后再试"]
        )

def optimize_resume(resume_content: str, job_description: str, analysis_result: dict) -> OptimizationResponse:
    """生成优化后的简历"""
    try:
        logger.info("开始生成优化简历")
        
        # 限制输入长度，避免请求过大
        max_length = 1000
        if len(resume_content) > max_length:
            resume_content = resume_content[:max_length] + "..."
            logger.warning(f"简历内容过长，已截断至{max_length}字符")
        if len(job_description) > max_length:
            job_description = job_description[:max_length] + "..."
            logger.warning(f"职位描述过长，已截断至{max_length}字符")
        
        # 构建提示词
        prompt = f"""请根据以下信息生成一份优化后的简历：

原始简历：
{resume_content}

职位描述：
{job_description}

分析结果：
匹配亮点：{', '.join(analysis_result.get('matching_highlights', []))}
主要缺口：{', '.join(analysis_result.get('key_gaps', []))}
优化建议：{', '.join(analysis_result.get('optimization_suggestions', []))}

请根据分析结果，生成一份针对该职位的优化后的简历，突出与职位匹配的部分，弥补缺口，并体现优化建议。"""

        logger.info(f"提示词长度: {len(prompt)}")

        # 调用DeepSeek API
        logger.info("调用DeepSeek API")
        logger.info(f"API URL: {settings.deepseek_api_url}")
        logger.info(f"API Key: {settings.deepseek_api_key[:5]}...{settings.deepseek_api_key[-5:]} ")
        
        # 构建请求数据
        request_data = {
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
        
        logger.info(f"请求数据大小: {len(json.dumps(request_data))} 字节")
        
        try:
            # 发送请求
            logger.info("发送API请求...")
            response = requests.post(
                settings.deepseek_api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.deepseek_api_key}"
                },
                json=request_data,
                timeout=30
            )

            # 检查响应状态
            logger.info(f"API响应状态码: {response.status_code}")
            if response.status_code != 200:
                logger.error(f"DeepSeek API调用失败: {response.text}")
                raise Exception(f"DeepSeek API调用失败: {response.text}")

            # 解析响应
            try:
                response_data = response.json()
                logger.info("成功解析API响应")
                logger.info(f"响应数据大小: {len(json.dumps(response_data))} 字节")
                
                optimized_resume = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")
                logger.info(f"优化简历长度: {len(optimized_resume)}")

                if not optimized_resume:
                    logger.error("生成优化简历失败，返回内容为空")
                    raise Exception("生成优化简历失败，请重试")

                logger.info("生成优化简历成功")
                return OptimizationResponse(optimized_resume=optimized_resume)
            except Exception as e:
                logger.error(f"解析API响应失败: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"调用DeepSeek API失败: {str(e)}")
            raise
    except Exception as e:
        logger.error(f"生成优化简历失败: {str(e)}")
        # 返回一个默认的响应，避免应用崩溃
        return OptimizationResponse(optimized_resume="简历优化服务暂时不可用，请稍后再试")

def get_template_list() -> List[Dict[str, str]]:
    """获取可用的简历模板列表"""
    templates = [
        {"id": "1", "name": "简约风格", "description": "简洁明了，突出重点"},
        {"id": "2", "name": "专业风格", "description": "正式专业，适合传统行业"},
        {"id": "3", "name": "创意风格", "description": "新颖独特，适合创意行业"},
        {"id": "4", "name": "技术风格", "description": "突出技术能力，适合IT行业"}
    ]
    return templates

def generate_template_resume(template_type: str, personal_info: dict, education: list, work_experience: list, skills: list, projects: list = None) -> TemplateResponse:
    """根据模板生成简历"""
    try:
        logger.info(f"开始生成{template_type}风格的简历")
        
        # 构建提示词
        prompt = f"""请根据以下信息，生成一份{template_type}风格的简历：

个人信息：
{json.dumps(personal_info, ensure_ascii=False)}

教育背景：
{json.dumps(education, ensure_ascii=False)}

工作经验：
{json.dumps(work_experience, ensure_ascii=False)}

技能：
{', '.join(skills)}

项目经验：
{json.dumps(projects, ensure_ascii=False) if projects else '无'}

请按照{template_type}风格，生成一份格式美观、内容完整的简历。"""

        logger.info(f"提示词长度: {len(prompt)}")

        # 调用DeepSeek API
        logger.info("调用DeepSeek API")
        
        # 构建请求数据
        request_data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的简历模板生成专家，擅长根据不同风格和提供的信息生成格式美观、内容完整的简历。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1500
        }
        
        try:
            # 发送请求
            logger.info("发送API请求...")
            response = requests.post(
                settings.deepseek_api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.deepseek_api_key}"
                },
                json=request_data,
                timeout=30
            )

            # 检查响应状态
            logger.info(f"API响应状态码: {response.status_code}")
            if response.status_code != 200:
                logger.error(f"DeepSeek API调用失败: {response.text}")
                raise Exception(f"DeepSeek API调用失败: {response.text}")

            # 解析响应
            try:
                response_data = response.json()
                logger.info("成功解析API响应")
                template_resume = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")

                if not template_resume:
                    logger.error("生成模板简历失败，返回内容为空")
                    raise Exception("生成模板简历失败，请重试")

                logger.info("生成模板简历成功")
                return TemplateResponse(template_resume=template_resume)
            except Exception as e:
                logger.error(f"解析API响应失败: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"调用DeepSeek API失败: {str(e)}")
            raise
    except Exception as e:
        logger.error(f"生成模板简历失败: {str(e)}")
        # 返回一个默认的响应，避免应用崩溃
        return TemplateResponse(template_resume="简历模板生成服务暂时不可用，请稍后再试")

def score_resume(resume_content: str, job_description: str) -> ScoreResponse:
    """对简历进行评分"""
    try:
        logger.info("开始对简历进行评分")
        
        # 构建提示词
        prompt = f"""请对以下简历与职位描述的匹配情况进行评分：

简历内容：
{resume_content}

职位描述：
{job_description}

请从以下几个方面进行评分（满分100分）：
1. 教育背景匹配度（0-20分）
2. 工作经验匹配度（0-30分）
3. 技能匹配度（0-25分）
4. 项目经验匹配度（0-15分）
5. 整体匹配度（0-10分）

请以JSON格式输出评分结果，包含以下字段：
- total_score: 总分（0-100）
- scores: 各个维度的评分，格式为{"教育背景": 分数, "工作经验": 分数, "技能": 分数, "项目经验": 分数, "整体匹配度": 分数}
- feedback: 针对各个维度的具体反馈和改进建议，格式为字符串数组

请确保评分客观公正，反馈具体有针对性。"""

        logger.info(f"提示词长度: {len(prompt)}")

        # 调用DeepSeek API
        logger.info("调用DeepSeek API")
        
        # 构建请求数据
        request_data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的简历评估专家，擅长对简历与职位描述的匹配情况进行客观公正的评分，并提供具体的反馈和改进建议。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1500
        }
        
        try:
            # 发送请求
            logger.info("发送API请求...")
            response = requests.post(
                settings.deepseek_api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.deepseek_api_key}"
                },
                json=request_data,
                timeout=30
            )

            # 检查响应状态
            logger.info(f"API响应状态码: {response.status_code}")
            if response.status_code != 200:
                logger.error(f"DeepSeek API调用失败: {response.text}")
                raise Exception(f"DeepSeek API调用失败: {response.text}")

            # 解析响应
            try:
                response_data = response.json()
                logger.info("成功解析API响应")
                score_content = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")

                if not score_content:
                    logger.error("评分失败，返回内容为空")
                    raise Exception("评分失败，请重试")

                # 去除可能的markdown代码块标记
                score_content = score_content.strip()
                if score_content.startswith('```json'):
                    score_content = score_content[7:]
                if score_content.startswith('```'):
                    score_content = score_content[3:]
                if score_content.endswith('```'):
                    score_content = score_content[:-3]
                score_content = score_content.strip()
                
                # 解析JSON
                score_result = json.loads(score_content)
                logger.info("成功解析评分结果")
                
                return ScoreResponse(
                    total_score=score_result.get("total_score", 0),
                    scores=score_result.get("scores", {}),
                    feedback=score_result.get("feedback", [])
                )
            except Exception as e:
                logger.error(f"解析API响应失败: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"调用DeepSeek API失败: {str(e)}")
            raise
    except Exception as e:
        logger.error(f"评分失败: {str(e)}")
        # 返回一个默认的响应，避免应用崩溃
        return ScoreResponse(
            total_score=0,
            scores={"教育背景": 0, "工作经验": 0, "技能": 0, "项目经验": 0, "整体匹配度": 0},
            feedback=["评分服务暂时不可用，请稍后再试"]
        )

def extract_keywords(text: str, top_n: int = 10) -> KeywordResponse:
    """提取文本中的关键词"""
    try:
        logger.info("开始提取关键词")
        
        # 构建提示词
        prompt = f"""请从以下文本中提取Top {top_n}个关键词，并为每个关键词计算重要性分数（0-1）：

{text}

请以JSON格式输出结果，包含以下字段：
- keywords: 关键词列表
- scores: 对应的重要性分数列表

请确保提取的关键词能够准确反映文本的主题和核心内容，分数越高表示关键词越重要。"""

        logger.info(f"提示词长度: {len(prompt)}")

        # 调用DeepSeek API
        logger.info("调用DeepSeek API")
        
        # 构建请求数据
        request_data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的关键词提取专家，擅长从文本中提取重要的关键词，并评估其重要性。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            # 发送请求
            logger.info("发送API请求...")
            response = requests.post(
                settings.deepseek_api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.deepseek_api_key}"
                },
                json=request_data,
                timeout=30
            )

            # 检查响应状态
            logger.info(f"API响应状态码: {response.status_code}")
            if response.status_code != 200:
                logger.error(f"DeepSeek API调用失败: {response.text}")
                raise Exception(f"DeepSeek API调用失败: {response.text}")

            # 解析响应
            try:
                response_data = response.json()
                logger.info("成功解析API响应")
                keyword_content = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")

                if not keyword_content:
                    logger.error("提取关键词失败，返回内容为空")
                    raise Exception("提取关键词失败，请重试")

                # 去除可能的markdown代码块标记
                keyword_content = keyword_content.strip()
                if keyword_content.startswith('```json'):
                    keyword_content = keyword_content[7:]
                if keyword_content.startswith('```'):
                    keyword_content = keyword_content[3:]
                if keyword_content.endswith('```'):
                    keyword_content = keyword_content[:-3]
                keyword_content = keyword_content.strip()
                
                # 解析JSON
                keyword_result = json.loads(keyword_content)
                logger.info("成功解析关键词结果")
                
                return KeywordResponse(
                    keywords=keyword_result.get("keywords", []),
                    scores=keyword_result.get("scores", [])
                )
            except Exception as e:
                logger.error(f"解析API响应失败: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"调用DeepSeek API失败: {str(e)}")
            raise
    except Exception as e:
        logger.error(f"提取关键词失败: {str(e)}")
        # 返回一个默认的响应，避免应用崩溃
        return KeywordResponse(
            keywords=[],
            scores=[]
        )

def analyze_skill_match(resume_skills: list, job_skills: list) -> SkillMatchResponse:
    """分析技能匹配度"""
    try:
        logger.info("开始分析技能匹配度")
        
        # 构建提示词
        prompt = f"""请分析以下简历技能与职位技能的匹配情况：

简历技能：
{', '.join(resume_skills)}

职位技能：
{', '.join(job_skills)}

请计算匹配度分数（0-1），并识别：
1. 匹配的技能
2. 缺失的技能
3. 推荐的相关技能

请以JSON格式输出结果，包含以下字段：
- match_score: 匹配度分数（0-1）
- matched_skills: 匹配的技能列表
- missing_skills: 缺失的技能列表
- recommended_skills: 推荐的相关技能列表

请确保分析客观准确，推荐的技能与职位相关。"""

        logger.info(f"提示词长度: {len(prompt)}")

        # 调用DeepSeek API
        logger.info("调用DeepSeek API")
        
        # 构建请求数据
        request_data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的技能匹配分析师，擅长分析简历技能与职位技能的匹配情况，并提供合理的技能推荐。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            # 发送请求
            logger.info("发送API请求...")
            response = requests.post(
                settings.deepseek_api_url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.deepseek_api_key}"
                },
                json=request_data,
                timeout=30
            )

            # 检查响应状态
            logger.info(f"API响应状态码: {response.status_code}")
            if response.status_code != 200:
                logger.error(f"DeepSeek API调用失败: {response.text}")
                raise Exception(f"DeepSeek API调用失败: {response.text}")

            # 解析响应
            try:
                response_data = response.json()
                logger.info("成功解析API响应")
                skill_content = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")

                if not skill_content:
                    logger.error("分析技能匹配度失败，返回内容为空")
                    raise Exception("分析技能匹配度失败，请重试")

                # 去除可能的markdown代码块标记
                skill_content = skill_content.strip()
                if skill_content.startswith('```json'):
                    skill_content = skill_content[7:]
                if skill_content.startswith('```'):
                    skill_content = skill_content[3:]
                if skill_content.endswith('```'):
                    skill_content = skill_content[:-3]
                skill_content = skill_content.strip()
                
                # 解析JSON
                skill_result = json.loads(skill_content)
                logger.info("成功解析技能匹配度结果")
                
                return SkillMatchResponse(
                    match_score=skill_result.get("match_score", 0.0),
                    matched_skills=skill_result.get("matched_skills", []),
                    missing_skills=skill_result.get("missing_skills", []),
                    recommended_skills=skill_result.get("recommended_skills", [])
                )
            except Exception as e:
                logger.error(f"解析API响应失败: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"调用DeepSeek API失败: {str(e)}")
            raise
    except Exception as e:
        logger.error(f"分析技能匹配度失败: {str(e)}")
        # 返回一个默认的响应，避免应用崩溃
        return SkillMatchResponse(
            match_score=0.0,
            matched_skills=[],
            missing_skills=[],
            recommended_skills=[]
        )
