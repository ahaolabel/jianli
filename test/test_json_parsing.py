import requests
import json
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 获取API Key
api_key = os.getenv("DEEPSEEK_API_KEY", "")
api_url = "https://api.deepseek.com/v1/chat/completions"

# 测试JSON解析
def test_json_parsing():
    print("测试JSON解析...")
    
    # 构建请求
    data = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "system",
                "content": "你是一个专业的简历分析专家，擅长分析简历与职位描述的匹配情况，并提供具体的优化建议。"
            },
            {
                "role": "user",
                "content": """请分析以下简历与职位描述的匹配情况：

简历内容：
# 张三

## 个人信息
- 邮箱：zhangsan@example.com
- 电话：13800138000

## 教育背景
- 北京大学，计算机科学硕士，2018-2021

## 工作经验
- 腾讯科技，软件工程师，2021-至今
  职责：负责后端服务开发，参与多个核心项目的架构设计和实现

## 技能
- Python
- Java
- Docker
- Kubernetes

职位描述：
我们正在寻找一位有经验的软件工程师，负责后端服务的开发和维护。要求：
1. 计算机相关专业本科及以上学历
2. 3年以上后端开发经验
3. 熟悉Python、Java等编程语言
4. 熟悉Docker、Kubernetes等容器技术
5. 有微服务架构经验者优先

请从以下三个方面进行分析：
1. 匹配亮点：简历中与职位描述匹配的部分
2. 主要缺口：简历中与职位描述不匹配或缺失的部分
3. 具体优化建议：针对缺口提出具体的优化建议

请以JSON格式输出分析结果，包含三个字段：matching_highlights、key_gaps、optimization_suggestions，每个字段都是字符串数组。"""
            }
        ],
        "temperature": 0.7,
        "max_tokens": 1000
    }
    
    try:
        # 发送请求
        response = requests.post(
            api_url,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            },
            json=data,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            response_data = response.json()
            content = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            print(f"\n原始响应内容:")
            print(content)
            print(f"\n内容长度: {len(content)}")
            
            # 尝试解析JSON
            try:
                print("\n尝试解析JSON...")
                result = json.loads(content)
                print("JSON解析成功!")
                print(f"解析结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
            except json.JSONDecodeError as e:
                print(f"JSON解析失败: {str(e)}")
                print("\n使用备用解析方法...")
                
                # 备用解析方法
                lines = content.split('\n')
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

                print(f"\n备用解析结果:")
                print(f"匹配亮点: {matching_highlights}")
                print(f"主要缺口: {key_gaps}")
                print(f"优化建议: {optimization_suggestions}")
        else:
            print(f"错误信息: {response.text}")
    except Exception as e:
        print(f"请求失败: {str(e)}")

if __name__ == "__main__":
    test_json_parsing()
