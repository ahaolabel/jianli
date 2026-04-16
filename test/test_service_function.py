import sys
sys.path.insert(0, 'c:\\Users\\11067\\Desktop\\jianli')

from app.services import analyze_resume
import signal

# 设置超时处理
def timeout_handler(signum, frame):
    raise TimeoutError("函数执行超时")

# 测试简历分析函数
def test_analyze_resume_function():
    print("测试analyze_resume函数...")
    
    resume_content = """# 张三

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
- Kubernetes"""

    job_description = """我们正在寻找一位有经验的软件工程师，负责后端服务的开发和维护。要求：
1. 计算机相关专业本科及以上学历
2. 3年以上后端开发经验
3. 熟悉Python、Java等编程语言
4. 熟悉Docker、Kubernetes等容器技术
5. 有微服务架构经验者优先"""

    try:
        print("开始调用analyze_resume函数...")
        result = analyze_resume(resume_content, job_description)
        print(f"\n分析结果:")
        print(f"匹配亮点: {result.matching_highlights}")
        print(f"主要缺口: {result.key_gaps}")
        print(f"优化建议: {result.optimization_suggestions}")
        print("\n测试成功！")
    except TimeoutError as e:
        print(f"\n测试超时: {str(e)}")
    except Exception as e:
        print(f"\n测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_analyze_resume_function()
