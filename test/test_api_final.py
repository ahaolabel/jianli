import requests
import json

# 测试根路径
def test_root():
    url = "http://localhost:8000/"
    response = requests.get(url)
    print(f"根路径状态码: {response.status_code}")
    print(f"根路径响应: {response.json()}")

# 测试分析简历API
def test_analyze_resume():
    url = "http://localhost:8000/api/analyze-resume"
    
    data = {
        "resume_content": "# 张三\n\n## 个人信息\n- 邮箱：zhangsan@example.com\n- 电话：13800138000\n\n## 教育背景\n- 北京大学，计算机科学硕士，2018-2021\n\n## 工作经验\n- 腾讯科技，软件工程师，2021-至今\n  职责：负责后端服务开发，参与多个核心项目的架构设计和实现\n\n## 技能\n- Python\n- Java\n- Docker\n- Kubernetes",
        "job_description": "我们正在寻找一位有经验的软件工程师，负责后端服务的开发和维护。要求：\n1. 计算机相关专业本科及以上学历\n2. 3年以上后端开发经验\n3. 熟悉Python、Java等编程语言\n4. 熟悉Docker、Kubernetes等容器技术\n5. 有微服务架构经验者优先"
    }
    
    print("测试分析简历API...")
    print(f"请求URL: {url}")
    
    try:
        response = requests.post(url, json=data, timeout=60)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("响应内容:")
            print(json.dumps(response.json(), ensure_ascii=False, indent=2))
        else:
            print(f"错误信息: {response.text}")
    except Exception as e:
        print(f"请求失败: {str(e)}")

if __name__ == "__main__":
    print("测试API接口...")
    test_root()
    test_analyze_resume()
    print("测试完成！")
