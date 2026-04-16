# 个人简历生成器

一个基于FastAPI和DeepSeek API的个人简历生成器，能够根据用户输入的信息生成专业的个人简历。

## 功能特性

- 接收用户输入的个人信息、教育背景、工作经验、技能等
- 调用DeepSeek API生成专业的简历内容
- 提供RESTful API接口
- 支持Docker部署

## 技术栈

- Python 3.10+
- FastAPI
- DeepSeek API
- Docker

## 安装与运行

### 方法一：使用Docker

1. 克隆仓库
   ```bash
   git clone <your-repo-url>
   cd jianli
   ```

2. 配置环境变量
   ```bash
   cp .env.example .env
   # 编辑.env文件，添加你的DeepSeek API Key
   ```

3. 构建并运行Docker容器
   ```bash
   docker build -t resume-generator .
   docker run -d -p 8000:8000 --env-file .env resume-generator
   ```

### 方法二：本地运行

1. 克隆仓库
   ```bash
   git clone <your-repo-url>
   cd jianli
   ```

2. 安装依赖
   ```bash
   pip install -r requirements.txt
   ```

3. 配置环境变量
   ```bash
   cp .env.example .env
   # 编辑.env文件，添加你的DeepSeek API Key
   ```

4. 启动应用
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000
   ```

## API文档

应用启动后，可以访问以下地址查看API文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API端点

### POST /api/generate-resume

生成个人简历

**请求体**：
```json
{
  "name": "张三",
  "email": "zhangsan@example.com",
  "phone": "13800138000",
  "education": [
    {
      "institution": "北京大学",
      "degree": "计算机科学硕士",
      "years": "2018-2021"
    }
  ],
  "experience": [
    {
      "company": "腾讯科技",
      "position": "软件工程师",
      "years": "2021-至今",
      "description": "负责后端服务开发，参与多个核心项目的架构设计和实现"
    }
  ],
  "skills": ["Python", "Java", "Docker", "Kubernetes"],
  "objective": "寻求一份挑战自我的软件工程师职位"
}
```

**响应**：
```json
{
  "resume": "# 张三\n\n## 个人信息\n- 邮箱：zhangsan@example.com\n- 电话：13800138000\n\n## 求职目标\n寻求一份挑战自我的软件工程师职位\n\n## 教育背景\n- 北京大学，计算机科学硕士，2018-2021\n\n## 工作经验\n- 腾讯科技，软件工程师，2021-至今\n  职责：负责后端服务开发，参与多个核心项目的架构设计和实现\n\n## 技能\n- Python\n- Java\n- Docker\n- Kubernetes"
}
```

### GET /

根路径，返回欢迎信息

### GET /health

健康检查端点

## 环境变量

- `DEEPSEEK_API_KEY`：DeepSeek API的API Key，必填

## 注意事项

- 请确保你的DeepSeek API Key有效且有足够的调用额度
- 生成简历的质量取决于输入信息的完整性和准确性
- 建议提供详细的教育背景和工作经验信息以获得更好的简历效果
