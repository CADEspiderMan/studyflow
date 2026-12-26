# StudyFlow

StudyFlow 是一个基于 FastAPI、PostgreSQL 和
DeepSeek API 开发的多用户 AI 学习任务管理后端系统。

支持用户身份认证、学习任务管理、学习数据统计、
AI 个性化学习计划生成、学习报告分析及结构化计划导入。

项目采用分层架构、依赖注入、统一异常处理和数据库
事务管理，并使用 pytest 进行自动化测试。


## 技术栈 

| 技术分类 | 使用技术 | 作用 |
| --- | --- | --- |
| 编程语言 | Python 3.12 | 后端业务开发 |
| Web 框架 | FastAPI | RESTful API 开发 |
| 数据库 | PostgreSQL | 用户与学习任务存储 |
|ORM | SQLAlchemy | 数据库查询与操作 |
|数据库迁移 | Alembic | 数据库结构版本管理 |
|数据校验 | Pydantic | 请求与响应数据校验 |
| 身份认证 | JWT (PyJWT) | 用户登录与身份验证 |
|密码哈希 | Argon2 | 用户密码安全存储 |
|自动化测试 | pytest、HTTPX | 接口与业务逻辑测试 |
|配置管理 | Pydantic Settings | 环境变量统一管理 |
|日志管理 | Python Logging | 业务日志与异常记录 |
|版本管理 | Git、GitHub | 代码版本管理 |
| 容器化 | Docker、Docker Compose | 多容器部署、网络通信与数据持久化 |
| 大模型接入 | DeepSeek API | 学习规划与报告生成 |
| 异步 HTTP 请求 | HTTPX | 大模型服务调用 |
| 提示词工程 | Prompt Engineering | 控制模型输出内容与格式 |
| 结构化输出 | JSON + Pydantic | AI 响应解析与数据校验 |


## 项目目录结构

```text
studyflow/
├── app/
│   ├── clients/
│   │   └── ai_client.py
│   ├── core/
│   │   └── config.py
│   ├── services/
│   │   ├── ai_service.py
│   │   └── service.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── router.py
│   ├── auth_router.py
│   ├── ai_router.py
│   ├── repository.py
│   ├── security.py
│   ├── dependencies.py
│   ├── exception_handlers.py
│   └── logging_config.py
├── tests/
├── alembic/
├── alembic.ini
├── requirements.txt
├── requirements-prod.txt
├── .dockerignore
├── .gitignore
├── .env.example
├── Dockerfile
├── compose.yaml
└── README.md

```


## 项目架构

本项目采用分层架构，将接口处理、业务逻辑与
数据库操作分离，提高代码的可维护性与可测试性。


```mermaid
flowchart TD
    A[客户端] --> B[FastAPI Router]
    B --> C[Service]
    B --> D[AIService]
    C --> E[Repository]
    D --> E
    D --> F[AIClient]
    E --> G[(PostgreSQL)]
    F --> H[DeepSeek API]
```


## 核心功能

- 用户管理：支持用户注册、登录及个人信息查询。
- 任务管理：支持任务 CRUD、分页查询与多条件筛选。
- 身份认证：基于 JWT 实现用户身份认证，
  使用 Argon2 进行密码哈希存储。
- 数据隔离：通过任务所有权校验实现多用户数据隔离，
  防止跨用户访问、修改和删除任务。
- 异常处理：通过自定义异常、全局异常处理器
  和数据库事务回滚机制处理异常。
- 自动化测试：使用 pytest 和 Mock 覆盖接口、
  业务逻辑、数据库操作及权限隔离等场景。
- 配置管理：使用 Pydantic Settings 集中管理环境配置。
- 日志管理：记录业务运行状态与异常信息。

### AI 学习助手

- AI 学习计划：根据用户的学习目标、当前水平、
  每日学习时间及计划周期生成个性化学习计划。
- 学习数据分析：统计任务完成率、任务状态及逾期情况，
  基于真实学习数据生成分析报告。
- 结构化输出：通过 JSON 解析、Pydantic 校验
  和业务规则校验处理大模型响应。
- 学习计划导入：支持用户确认并批量导入学习任务，
  使用事务管理保证批量操作的一致性。
- AI 异常处理：统一处理请求超时、响应异常、
  内容截断等情况。


## AI 学习管理业务闭环

```mermaid
flowchart TD
    A[用户提出学习目标] --> B[DeepSeek 生成学习计划]
    B --> C[JSON 解析与 Pydantic 校验]
    C --> D[业务规则校验]
    D --> E[用户确认或修改计划]
    E --> F[批量导入 PostgreSQL]
    F --> G[执行学习任务]
    G --> H[统计学习进度]
    H --> I[AI 生成学习分析报告]
    I --> J[调整下一阶段学习目标]
    J --> A
```


## API接口文档

| 方法 | 接口 | 功能 | 认证|
| --- | --- | --- | --- |
|POST| /auth/register |	用户注册 | 否 |
|POST| /auth/login | 用户登录 | 否 |
|GET| /auth/me | 获取当前用户 | 是 |
|POST| /tasks/ | 创建任务 | 是 |
|GET| /tasks/ | 查询任务列表 | 是 |
|GET| /tasks/{task_id} | 查询单个任务 | 是 |
|PATCH| /tasks/{task_id} | 部分更新任务 | 是 |
|DELETE| /tasks/{task_id} | 删除任务 | 是 |
|POST	| /ai/study-plan | 生成文本学习计划 | 是 |
|POST | /ai/study-report | 生成学习分析报告 | 是 |
|POST	| /ai/structured-study-plan	| 生成结构化学习计划 | 是 |
|POST | /ai/import-study-plan | 批量导入学习计划 | 是 |


## 任务列表筛选参数
|参数 | 类型 | 用途|
| --- | --- | --- |
|skip | int | 跳过的任务数量，默认 0|
|limit | int | 返回数量，默认 10，最大 100|
|status	| str | 按任务状态筛选|
|priority | str | 按优先级筛选|
|due_date | date | 按截止日期筛选|


## 环境要求

- Python 3.12
- PostgreSQL
- Git
- Docker（可选，部署配置尚未实际验证）


## 克隆项目

```bash
git clone https://github.com/CADESpiderMan/studyflow.git
cd studyflow
```

## 创建虚拟环境

Windows 环境：
```powershell
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
```

## 安装项目依赖

```bash
python -m pip install -r requirements-prod.txt
```


## 安装测试依赖

```bash
python -m pip install pytest httpx
```

创建独立的 studyflow_test 数据库，配置 .env.test，然后执行
```bash
python -m alembic -x env=test upgrade head
python -m pytest tests/ -v --tb=short
```


## 配置环境变量
```bash
Copy-Item .env.example .env
```

修改 .env 中的数据库连接地址和 JWT 密钥，并提前在 PostgreSQL 中创建对应的数据库和用户

如需使用 AI 学习助手功能，还需配置：

- AI_API_KEY：大模型 API 密钥
- AI_BASE_URL：大模型服务地址
- AI_MODEL：使用的模型名称

真实密钥仅保存在本地环境变量文件中，
禁止提交至 GitHub。

## 执行数据库迁移

```bash
python -m alembic upgrade head
```

## 启动项目

```bash
python -m uvicorn app.main:app --reload
```

启动后访问：
- Swagger UI：http://127.0.0.1:8000/docs
- ReDoc：http://127.0.0.1:8000/redoc


## 自动化测试

项目使用 pytest 进行自动化测试，覆盖：

- Schema 数据校验
- Repository 数据库操作
- Service 业务逻辑
- API 接口测试
- JWT 身份认证
- 多用户权限隔离
- 异常处理与事务回滚

测试使用独立的 PostgreSQL 测试数据库。

配置 .env.test 并完成测试数据库迁移后，
运行以下命令：

```bash
python -m pytest tests/ -v
```

最近一次已确认的测试结果：110 passed。



## 开发路线

- [x] 用户注册、登录与 JWT 身份认证
- [x] 学习任务 CRUD
- [x] 分层架构与权限隔离
- [x] 全局异常处理
- [x] 自动化测试
- [x] AI 大模型 API 接入
- [x] 学习任务统计与数据分析
- [x] AI 学习计划与报告生成
- [x] AI 结构化输出与业务校验
- [x] 学习计划批量导入
- [x] Docker 实际部署验证
- [x] PostgreSQL Volume 数据持久化验证
- [ ] Embedding 与向量检索
- [ ] RAG 知识库
- [ ] Agent 智能任务规划