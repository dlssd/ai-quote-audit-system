# 企业 AI 智能报价审核系统

## 1. 项目介绍

企业 AI 智能报价审核系统是一个面向制造业报价审核场景的可运行 MVP。工作人员可以粘贴客户原始报价文本，由 AI 提取结构化字段，系统再通过确定性的 Python 业务逻辑检查缺失信息和金额异常，最终由工作人员人工复核并确认保存。

核心流程：

```text
客户原始报价
→ AI 结构化提取
→ 缺失字段检测
→ Python 金额计算
→ 金额异常检测
→ 人工复核
→ 确认保存
→ SQLite 持久化
```

本项目优先保证核心业务闭环、数据正确性和异常处理，不以商业级完整功能或复杂 UI 为目标。

## 2. 核心设计原则

- AI 只负责非确定性的文本信息提取，不负责金额计算和业务判断。
- 客户没有明确提供的数据必须保持 `null`，禁止 AI 根据常识猜测或补全。
- `quantity × unit_price` 由 Python `Decimal` 计算，避免依赖模型计算或浮点误差。
- AI 识别结果不能直接成为正式业务数据，必须经过人工复核。
- 人工确认时，后端基于 `confirmed_result` 重新计算金额，并重新生成 `missing_fields` 和 `anomalies`。
- `customer_total_price` 使用人工最终确认的数据参与金额校验。
- `ai_result` 与 `confirmed_result` 分开保存，保留 AI 初始识别结果和人工正式结果。

## 3. 技术栈

前端：

- React
- TypeScript
- Vite

后端：

- Python
- FastAPI
- Pydantic
- SQLite
- httpx
- pypdf
- python-docx

测试：

- pytest
- FastAPI TestClient
- httpx MockTransport

运行封装：

- Docker
- Docker Compose

## 4. 项目结构

```text
AI智能报价审核系统/
├─ README.md
├─ .gitignore
├─ compose.yaml
├─ scripts/
│  └─ verify.ps1
├─ backend/
│  ├─ .env.example
│  ├─ .dockerignore
│  ├─ Dockerfile
│  ├─ requirements.txt
│  ├─ pytest.ini
│  ├─ app/
│  │  ├─ main.py                  # FastAPI 应用入口、CORS 和异常响应
│  │  ├─ ai/
│  │  │  ├─ base.py              # AIExtractor 抽象接口
│  │  │  ├─ factory.py           # Mock/Real 模式选择
│  │  │  ├─ mock_extractor.py    # 无需 API Key 的保守提取器
│  │  │  └─ real_extractor.py    # OpenAI-compatible 真实模型提取器
│  │  ├─ api/
│  │  │  └─ quotes.py            # 报价 API 路由
│  │  ├─ core/
│  │  │  ├─ config.py            # 环境变量配置
│  │  │  └─ exceptions.py        # 统一业务异常
│  │  ├─ db/
│  │  │  ├─ models.py            # SQLite 表结构
│  │  │  └─ repository.py        # 数据持久化
│  │  ├─ file_parsing/
│  │  │  └─ parser.py            # PDF、DOCX、TXT 纯文本提取
│  │  ├─ schemas/
│  │  │  └─ quote.py             # Pydantic 请求、响应和报价模型
│  │  └─ services/
│  │     ├─ quote_service.py      # 报价业务编排
│  │     └─ validation_service.py # 金额、缺失字段和异常规则
│  ├─ data/
│  │  └─ .gitkeep
│  └─ tests/
│     ├─ conftest.py
│     ├─ test_confirm_business_rules.py
│     ├─ test_file_analysis_api.py
│     ├─ test_mock_extractor.py
│     ├─ test_quote_api.py
│     ├─ test_real_extractor.py
│     └─ test_validation_service.py
└─ frontend/
   ├─ .env.example
   ├─ .dockerignore
   ├─ Dockerfile
   ├─ package.json
   ├─ package-lock.json
   ├─ vite.config.ts
   ├─ index.html
   └─ src/
      ├─ App.tsx
      ├─ main.tsx
      ├─ styles.css
      ├─ components/
      │  ├─ AmountAudit.tsx
      │  ├─ MissingFieldsAlert.tsx
      │  ├─ QuoteInput.tsx
      │  ├─ RecentQuotes.tsx
      │  └─ ReviewForm.tsx
      ├─ services/
      │  └─ api.ts
      ├─ types/
      │  └─ quote.ts
      └─ utils/
         └─ quote.ts
```

`node_modules`、`.venv`、`__pycache__`、构建产物和本地数据库未列入项目结构，也不应提交 Git。

## 5. 如何启动

### 5.1 后端

首次运行时，在项目根目录执行：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

启动 FastAPI：

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

服务地址：

- FastAPI：<http://127.0.0.1:8000>
- Swagger：<http://127.0.0.1:8000/docs>
- 健康检查：<http://127.0.0.1:8000/health>

### 5.2 前端

另开一个终端，在项目根目录执行：

```powershell
cd frontend
npm install
npm run dev
```

前端默认地址：<http://127.0.0.1:5173>

前端 API 地址由 `frontend/.env.example` 中的 `VITE_API_BASE_URL` 配置，默认连接 `http://127.0.0.1:8000`。

## Docker 快速启动

项目根目录提供 `compose.yaml`，默认使用 Mock AI，不需要 API Key 即可完整演示。

构建并启动：

```powershell
docker compose up --build
```

访问地址：

- 前端：<http://127.0.0.1:5173>
- API：<http://127.0.0.1:8000>
- Swagger：<http://127.0.0.1:8000/docs>

SQLite 数据保存在 Docker 命名卷 `quote_data` 中。停止服务但保留数据：

```powershell
docker compose down
```

如需接入真实模型，可在启动 Compose 前设置 `AI_MODE=real`、`AI_API_KEY`、`AI_BASE_URL` 和 `AI_MODEL` 环境变量。Compose 文件和镜像中不包含任何真实凭据。

Windows 本地最终验证脚本：

```powershell
.\scripts\verify.ps1
```

脚本依次执行后端 pytest 和前端生产构建，任一环节失败都会返回非零退出码。

## 6. AI 模型设计

项目通过 `AIExtractor` 抽象接口隔离 AI 提取层与业务层，目前实现两种提取器。

### MockAIExtractor

- 不需要 API Key。
- 基于明确标签进行保守提取。
- 未明确提供的字段保持 `null`。
- 可以完整演示输入、提取、缺失检查、金额校验、人工确认和持久化流程。

### RealAIExtractor

面向 OpenAI-compatible Chat Completions API，支持：

- Structured Output / JSON Schema 优先调用。
- 服务不支持 Structured Output 时使用同一真实模型进行严格 JSON fallback，不会切换 Mock。
- Markdown JSON code block 处理。
- Pydantic 数据校验和字段类型校验。
- Timeout、网络异常和 HTTP 异常处理。
- 空响应、非法 JSON 和 Schema 校验错误处理。

RealAIExtractor 只返回现有 `QuoteData` 结构，不生成程序金额、缺失字段或金额异常。这些确定性规则仍由 Python Service 执行。

RealAIExtractor 已通过 `httpx.MockTransport` 自动化测试验证。由于当前提交环境没有配置真实第三方模型 API Key，尚未进行真实模型在线调用验证，不能视为已经完成第三方 API 在线联调。

## 7. 环境变量

后端环境变量示例位于 `backend/.env.example`：

```env
AI_MODE=mock
AI_API_KEY=
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=
```

- `AI_MODE=mock`：使用 `MockAIExtractor`，无需模型 API Key。
- `AI_MODE=real`：使用 `RealAIExtractor`。
- `AI_API_KEY`：真实模型 API Key。
- `AI_BASE_URL`：OpenAI-compatible API 基础地址，也可填写完整 `/chat/completions` 地址。
- `AI_MODEL`：真实模型名称。

使用真实模型时，将示例文件复制为 `backend/.env` 并填写配置。真实 `.env` 已被 `.gitignore` 忽略，不应提交 Git。Real 模式调用失败会返回明确错误，不会静默切换到 Mock。

## 8. 数据保存

系统使用 SQLite 持久化报价记录。默认数据库位置：

```text
backend/data/quotes.db
```

可以通过 `QUOTE_DB_PATH` 环境变量覆盖默认位置。

`quotes` 表主要保存：

- `raw_text`：客户原始报价文本。
- `ai_result`：AI 初始识别结果 JSON。
- `confirmed_result`：人工最终确认结果 JSON。
- `calculated_total_price`：Python 计算金额。
- `customer_total_price`：当前人工确认的客户填写金额。
- `missing_fields`：缺失字段 JSON 数组。
- `anomalies`：金额异常 JSON 数组。
- `status`：`PENDING_REVIEW` 或 `CONFIRMED`。
- `created_at`：创建时间。

表中还保存 `updated_at` 和 `confirmed_at`，用于记录更新时间与确认时间。本地数据库文件已加入 `.gitignore`。

## 9. API

| 方法 | 路径 | 作用 |
|---|---|---|
| POST | `/api/quotes/analyze` | 接收 `raw_text`，执行 AI 提取、Python 金额计算、缺失检测和异常检测，并创建待审核记录。 |
| POST | `/api/quotes/analyze-file` | 接收不超过 10MB 的 PDF、DOCX 或 TXT，提取文本后复用现有报价分析流程。 |
| PUT | `/api/quotes/{quote_id}/confirm` | 保存人工 `confirmed_result`，重新执行全部确定性规则并更新为已确认。 |
| GET | `/api/quotes` | 分页查询最近审核记录，可按状态过滤。 |
| GET | `/health` | 服务健康检查。 |

具体请求和响应结构可通过 Swagger 查看。

## 10. 已完成功能

- 客户原始报价文本录入。
- PDF 文本型文件上传识别。
- DOCX 文件上传识别，包括段落和表格单元格文本。
- UTF-8 TXT 文件上传识别，包括 BOM 处理。
- 11 个报价字段的结构化提取和人工编辑。
- Mock/Real AI 模式切换。
- AI 缺失字段保持 `null`。
- Python `Decimal` 金额计算。
- 客户金额与程序金额异常检测及差额展示。
- 缺失字段提示。
- 人工修改识别结果后进入“待重新校验”状态，确认保存后由后端重新计算金额与异常。
- 人工确认后重新计算金额、缺失字段和异常。
- `ai_result` 与 `confirmed_result` 分开保存。
- `PENDING_REVIEW`、`CONFIRMED` 状态管理。
- SQLite 持久化。
- 最近审核记录支持待审核、已确认、金额异常统计与筛选。
- 历史审核记录支持点击查看详情，可查看原始需求、AI 识别结果、人工确认结果、金额、异常和审核时间。
- PDF、DOCX、TXT 文件识别功能已验证保持正常。
- AI、数据库和请求异常处理。
- 桌面端优先并具备基本移动端适配的单页审核工作台。
- 后端自动化测试和前端生产构建验证。
- Docker Compose 双服务运行封装，默认使用 Mock AI。

## 11. 未完成功能

本次 MVP 没有实现以下扩展能力：

- Excel 上传解析。
- 图片 OCR。
- 扫描 PDF / 图片 OCR。
- 旧版 `.doc` 文件解析。
- 一张报价中的多产品明细。
- 用户登录与权限系统。

这些内容属于后续可扩展功能，不属于当前 MVP 的缺陷。

## 12. 已知问题

- RealAIExtractor 尚未完成真实第三方模型在线联调，目前仅通过 MockTransport 自动化测试验证请求、响应和异常处理。
- 当前以单条产品报价为核心场景，不支持一段文本内的多产品明细结构。
- 当前 PDF 仅支持包含可提取文本层的文件，暂不支持扫描 PDF 或图片 OCR。
- 暂不支持旧版 `.doc`，Word 文件仅支持 `.docx`。
- pytest 当前会显示一条 Starlette TestClient/httpx dependency deprecation warning，不影响功能和测试结果。

## 13. 自动化测试

在 `backend` 目录运行：

```powershell
.\.venv\Scripts\python.exe -m pytest
```

当前结果：

```text
29 passed
```

前端生产构建已通过，PDF 文本型文件识别验证通过。

测试覆盖：

- 正常报价与金额一致。
- 缺失字段识别。
- 金额异常与差额。
- 人工修改数量后重新计算。
- 人工补充缺失字段。
- 人工删除字段。
- AI 原始结果与人工结果分开保存。
- Real AI 合法 JSON 和 Markdown JSON code block 解析。
- Structured Output 不支持时的严格 JSON fallback。
- 网络异常和配置错误。
- 非法 JSON。
- Pydantic 字段类型与 Schema 校验失败。
- TXT、DOCX 和文本型 PDF 上传、解析并进入现有分析流程。
- 空文件和不支持文件类型拒绝。

## 14. AI Coding 使用情况

使用工具：Codex。

AI 主要帮助完成：

- 项目结构搭建。
- FastAPI 与 React/TypeScript 代码实现。
- 自动化测试代码。
- 构建、联调和错误排查。
- 前端审核体验和审核台账增强。
- README 整理。

由开发者确认的核心技术决策：

- AI 与确定性业务规则分离。
- AI 禁止猜测，缺失和不确定信息保持 `null`。
- 金额必须由 Python `Decimal` 计算。
- AI 初始结果与人工正式结果分离。
- 人工确认后重新执行金额、缺失字段和异常规则。
- SQLite 数据结构和审核状态设计。
- Mock / Real AI 解耦。

AI Coding 过程中出现的错误或风险，通过 pytest、前后端实际联调、Swagger/OpenAPI 检查和人工业务场景验收发现并验证。项目没有声称所有代码完全手写；最终业务规则和交付结果由开发者确认。

本轮使用 Codex 辅助完成前端“待重新校验”体验、最近审核记录统计筛选和历史详情展示；核心业务逻辑以及后端确定性金额计算原则保持不变。

## 15. 演示建议

### 15.1 正常金额

```text
客户：广东天云工程有限公司
产品：市政护栏
规格：1800mm × 1200mm
材质：304 不锈钢
数量：20 套
单价：380 元/套
客户填写总金额：7600 元
交货要求：本月底完成
备注：表面喷涂黑色
```

预期：程序金额为 7600，金额校验通过。

### 15.2 金额异常

```text
客户：广州 XX 工程有限公司
产品：护栏
规格：1800mm × 1200mm
数量：20 套
单价：380 元/套
客户填写总金额：6800 元
```

预期：程序金额为 7600，客户金额为 6800，显示金额异常和差额 800。

### 15.3 单价缺失

```text
客户：佛山 XX 金属制品有限公司
产品：围栏
规格：1500mm
材质：铝合金
数量：30 套
要求尽快交货。
```

预期：`unit_price` 保持 `null`，程序金额为空，并提示工作人员补充单价。
