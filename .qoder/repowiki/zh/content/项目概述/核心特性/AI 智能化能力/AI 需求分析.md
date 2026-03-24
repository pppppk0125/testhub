# AI 需求分析

<cite>
**本文档引用的文件**
- [apps/requirement_analysis/models.py](file://apps/requirement_analysis/models.py)
- [apps/requirement_analysis/services.py](file://apps/requirement_analysis/services.py)
- [apps/requirement_analysis/views.py](file://apps/requirement_analysis/views.py)
- [apps/requirement_analysis/advanced_analyzer.py](file://apps/requirement_analysis/advanced_analyzer.py)
- [apps/requirement_analysis/ai_models.py](file://apps/requirement_analysis/ai_models.py)
- [apps/requirement_analysis/urls.py](file://apps/requirement_analysis/urls.py)
- [apps/requirement_analysis/serializers.py](file://apps/requirement_analysis/serializers.py)
- [apps/requirement_analysis/migrations/0001_initial.py](file://apps/requirement_analysis/migrations/0001_initial.py)
- [frontend/src/api/requirement-analysis.js](file://frontend/src/api/requirement-analysis.js)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue)
- [README.md](file://README.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向 TestHub 平台的 AI 需求分析功能，系统化阐述需求文档上传与解析机制、业务需求提取算法、需求文档状态管理、分析报告生成流程。文档聚焦 RequirementDocument、RequirementAnalysis、BusinessRequirement 等核心模型的设计原理与数据流转过程，涵盖需求文档类型支持（PDF、DOCX、TXT、MD）、OCR 文本提取、需求结构化存储、分析任务调度等技术实现，并提供 API 接口说明、配置参数、使用示例与故障排除指南。

## 项目结构
AI 需求分析模块位于 apps/requirement_analysis，采用 Django 应用的标准分层结构：
- models.py：定义需求文档、分析记录、业务需求、测试用例、任务与配置等数据模型
- services.py：封装文档处理、AI 分析服务与任务调度逻辑
- views.py：提供 REST API 视图集与特殊端点（上传并分析、文本分析）
- advanced_analyzer.py：高级需求分析器，实现结构化需求提取与质量评估
- ai_models.py：AI 模型配置与服务（兼容 OpenAI 格式）
- urls.py、serializers.py：路由与序列化器
- migrations/0001_initial.py：初始数据库迁移
- 前端位于 frontend/src/views/requirement-analysis 与 frontend/src/api/requirement-analysis.js，提供配置检查、生成流程与 UI 展示

```mermaid
graph TB
subgraph "后端"
M["models.py<br/>数据模型"]
S["services.py<br/>文档处理/AI服务/任务调度"]
V["views.py<br/>视图集/API端点"]
A["advanced_analyzer.py<br/>高级分析器"]
AM["ai_models.py<br/>AI模型配置/服务"]
U["urls.py<br/>路由"]
SER["serializers.py<br/>序列化器"]
MG["migrations/0001_initial.py<br/>数据库迁移"]
end
subgraph "前端"
FE_API["frontend/src/api/requirement-analysis.js<br/>API封装"]
FE_VIEW["frontend/src/views/requirement-analysis/RequirementAnalysisView.vue<br/>需求分析视图"]
end
FE_VIEW --> FE_API
FE_API --> V
V --> S
S --> M
S --> A
S --> AM
U --> V
SER --> V
MG --> M
```

**图表来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/services.py:27-140](file://apps/requirement_analysis/services.py#L27-L140)
- [apps/requirement_analysis/views.py:52-120](file://apps/requirement_analysis/views.py#L52-L120)
- [apps/requirement_analysis/advanced_analyzer.py:17-70](file://apps/requirement_analysis/advanced_analyzer.py#L17-L70)
- [apps/requirement_analysis/ai_models.py:18-136](file://apps/requirement_analysis/ai_models.py#L18-L136)
- [apps/requirement_analysis/urls.py:1-40](file://apps/requirement_analysis/urls.py#L1-L40)
- [apps/requirement_analysis/serializers.py:1-120](file://apps/requirement_analysis/serializers.py#L1-L120)
- [apps/requirement_analysis/migrations/0001_initial.py:15-210](file://apps/requirement_analysis/migrations/0001_initial.py#L15-L210)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:1-120](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L1-L120)

**章节来源**
- [README.md:383-400](file://README.md#L383-L400)
- [apps/requirement_analysis/urls.py:1-40](file://apps/requirement_analysis/urls.py#L1-L40)

## 核心组件
- RequirementDocument：需求文档模型，支持 PDF、DOCX、TXT、MD；维护状态（已上传/分析中/分析完成/分析失败）、上传者、项目、文件大小、提取文本等
- RequirementAnalysis：需求分析记录，关联单一文档，存储分析报告、需求数量、分析耗时
- BusinessRequirement：业务需求模型，包含需求编号、名称、类型、模块、级别、评审人、预计工时、描述、验收标准等
- GeneratedTestCase：生成的测试用例，包含用例编号、标题、优先级、前置条件、测试步骤、预期结果、状态、生成/评审模型、评论等
- AnalysisTask：分析任务模型，支持需求分析、用例生成、用例评审三类任务，记录状态、进度、结果、错误信息、开始/完成时间
- AIModelConfig/PromptConfig/GenerationConfig：AI 模型配置、提示词配置、生成行为配置，支持多模型与角色分离
- AIModelService：统一的 AI 模型服务，封装 OpenAI 兼容 API 调用、流式输出、续写控制、错误处理
- DocumentProcessor：文档处理器，支持 PDF/DOCX/TXT/MD 文本提取
- AIService：AI 服务封装，提供需求分析、测试用例生成与评审
- AdvancedTestRequirementAnalyzer：高级需求分析器，实现章节识别、测试类型与场景识别、质量评估与风险分析

**章节来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/models.py:117-160](file://apps/requirement_analysis/models.py#L117-L160)
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)
- [apps/requirement_analysis/models.py:199-279](file://apps/requirement_analysis/models.py#L199-L279)
- [apps/requirement_analysis/models.py:281-325](file://apps/requirement_analysis/models.py#L281-L325)
- [apps/requirement_analysis/models.py:327-417](file://apps/requirement_analysis/models.py#L327-L417)
- [apps/requirement_analysis/ai_models.py:18-136](file://apps/requirement_analysis/ai_models.py#L18-L136)
- [apps/requirement_analysis/services.py:27-140](file://apps/requirement_analysis/services.py#L27-L140)
- [apps/requirement_analysis/services.py:91-140](file://apps/requirement_analysis/services.py#L91-L140)
- [apps/requirement_analysis/advanced_analyzer.py:17-70](file://apps/requirement_analysis/advanced_analyzer.py#L17-L70)

## 架构总览
AI 需求分析的整体架构由“前端交互 → 后端视图 → 服务层 → 模型层”构成，支持同步与异步流程，结合高级分析器与 AI 模型服务实现结构化需求提取与测试用例生成。

```mermaid
sequenceDiagram
participant FE as "前端界面<br/>RequirementAnalysisView.vue"
participant API as "API封装<br/>requirement-analysis.js"
participant V as "视图集<br/>views.py"
participant SVC as "服务层<br/>services.py"
participant DOC as "文档处理器<br/>DocumentProcessor"
participant ADV as "高级分析器<br/>AdvancedTestRequirementAnalyzer"
participant AI as "AI模型服务<br/>AIModelService"
FE->>API : "提交生成请求"
API->>V : "POST /requirement-analysis/testcase-generation/generate/"
V->>SVC : "创建任务/启动生成"
SVC->>DOC : "提取文档文本"
DOC-->>SVC : "返回文本内容"
SVC->>ADV : "高级需求分析"
ADV-->>SVC : "结构化需求/报告"
SVC->>AI : "调用AI生成用例"
AI-->>SVC : "返回用例内容"
SVC-->>V : "返回任务ID/进度"
V-->>FE : "SSE/轮询返回进度与结果"
```

**图表来源**
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:722-800](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L722-L800)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)
- [apps/requirement_analysis/views.py:580-765](file://apps/requirement_analysis/views.py#L580-L765)
- [apps/requirement_analysis/services.py:357-430](file://apps/requirement_analysis/services.py#L357-L430)
- [apps/requirement_analysis/services.py:27-89](file://apps/requirement_analysis/services.py#L27-L89)
- [apps/requirement_analysis/advanced_analyzer.py:29-70](file://apps/requirement_analysis/advanced_analyzer.py#L29-L70)
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)

## 详细组件分析

### 数据模型与关系
```mermaid
classDiagram
class RequirementDocument {
+id
+title
+file
+document_type
+status
+uploaded_by
+project
+file_size
+extracted_text
+created_at
+updated_at
}
class RequirementAnalysis {
+id
+document
+analysis_report
+requirements_count
+analysis_time
+created_at
+updated_at
}
class BusinessRequirement {
+id
+requirement_id
+requirement_name
+requirement_type
+parent_requirement
+module
+requirement_level
+reviewer
+estimated_hours
+description
+acceptance_criteria
+created_at
+updated_at
}
class GeneratedTestCase {
+id
+case_id
+title
+priority
+precondition
+test_steps
+expected_result
+status
+generated_by_ai
+reviewed_by_ai
+review_comments
+created_at
+updated_at
}
class AnalysisTask {
+id
+task_id
+task_type
+document
+status
+progress
+result
+error_message
+started_at
+completed_at
+created_at
}
RequirementDocument "1" <-- "1" RequirementAnalysis : "一对一"
RequirementAnalysis "1" --> "*" BusinessRequirement : "一对多"
BusinessRequirement "1" --> "*" GeneratedTestCase : "一对多"
RequirementDocument "1" --> "*" AnalysisTask : "一对多"
```

**图表来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/models.py:117-160](file://apps/requirement_analysis/models.py#L117-L160)
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)
- [apps/requirement_analysis/models.py:199-279](file://apps/requirement_analysis/models.py#L199-L279)
- [apps/requirement_analysis/models.py:327-417](file://apps/requirement_analysis/models.py#L327-L417)

**章节来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/migrations/0001_initial.py:15-210](file://apps/requirement_analysis/migrations/0001_initial.py#L15-L210)

### 文档上传与解析流程
- 支持类型：PDF、DOCX、TXT、MD
- 文本提取：根据文档类型调用对应提取方法，统一返回文本
- 状态管理：上传后默认“已上传”，触发分析后进入“分析中”，成功则“分析完成”，失败则“分析失败”
- 视图端点：RequirementDocumentViewSet.analyze、views.upload_and_analyze、views.analyze_text

```mermaid
flowchart TD
Start(["开始：上传/粘贴需求"]) --> TypeCheck["判断文档类型"]
TypeCheck --> Extract["调用 DocumentProcessor 提取文本"]
Extract --> SaveText["保存 extracted_text 到文档"]
SaveText --> CreateAnalysis["创建 RequirementAnalysis 记录"]
CreateAnalysis --> SaveReqs["保存 BusinessRequirement 列表"]
SaveReqs --> UpdateDocStatus["更新文档状态为分析完成"]
UpdateDocStatus --> End(["结束"])
```

**图表来源**
- [apps/requirement_analysis/views.py:63-186](file://apps/requirement_analysis/views.py#L63-L186)
- [apps/requirement_analysis/views.py:580-765](file://apps/requirement_analysis/views.py#L580-L765)
- [apps/requirement_analysis/services.py:27-89](file://apps/requirement_analysis/services.py#L27-L89)
- [apps/requirement_analysis/services.py:357-430](file://apps/requirement_analysis/services.py#L357-L430)

**章节来源**
- [apps/requirement_analysis/views.py:52-186](file://apps/requirement_analysis/views.py#L52-L186)
- [apps/requirement_analysis/views.py:580-765](file://apps/requirement_analysis/views.py#L580-L765)
- [apps/requirement_analysis/services.py:27-89](file://apps/requirement_analysis/services.py#L27-L89)

### 高级需求分析算法
- 预处理：清理文本、规范化换行、识别章节
- 全面分析：基于文本内容生成测试类型、测试场景、功能模块覆盖分析
- 结构化提取：将分析结果转化为结构化需求，包含需求编号、名称、类型、模块、级别、描述、验收标准等
- 质量评估与风险分析：评估功能复杂度、数据复杂度、集成复杂度、测试覆盖度、高风险测试点识别

```mermaid
flowchart TD
A["输入需求文本"] --> B["文档预处理"]
B --> C["识别测试类型与场景"]
C --> D["识别功能模块与用户角色"]
D --> E["生成测试覆盖分析"]
E --> F["结构化需求提取"]
F --> G["质量评估与风险分析"]
G --> H["生成最终报告"]
```

**图表来源**
- [apps/requirement_analysis/advanced_analyzer.py:29-70](file://apps/requirement_analysis/advanced_analyzer.py#L29-L70)
- [apps/requirement_analysis/advanced_analyzer.py:111-153](file://apps/requirement_analysis/advanced_analyzer.py#L111-L153)
- [apps/requirement_analysis/advanced_analyzer.py:744-755](file://apps/requirement_analysis/advanced_analyzer.py#L744-L755)

**章节来源**
- [apps/requirement_analysis/advanced_analyzer.py:17-70](file://apps/requirement_analysis/advanced_analyzer.py#L17-L70)
- [apps/requirement_analysis/advanced_analyzer.py:744-755](file://apps/requirement_analysis/advanced_analyzer.py#L744-L755)

### AI 模型服务与流式输出
- 统一接口：AIModelService.call_openai_compatible_api 支持 DeepSeek、Qwen 等模型
- 流式输出：call_openai_compatible_api_stream 支持实时续写、finish_reason 控制、回调保存
- 用例生成：generate_test_cases 与 review_test_cases 分别调用写作者与评审者模型
- 超时与兼容：禁用 HTTP/2，显式设置连接/读取/写入/连接池超时，增强兼容性

```mermaid
sequenceDiagram
participant SVC as "服务层"
participant AI as "AIModelService"
participant LLM as "外部LLM API"
SVC->>AI : "call_openai_compatible_api_stream(messages)"
AI->>LLM : "POST /chat/completions (stream=true)"
LLM-->>AI : "SSE流式返回"
AI-->>SVC : "逐块回调/最终内容"
SVC->>AI : "review_test_cases(test_cases)"
AI->>LLM : "POST /chat/completions (stream=false)"
LLM-->>AI : "完整响应"
AI-->>SVC : "评审结果"
```

**图表来源**
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [apps/requirement_analysis/ai_models.py:142-200](file://apps/requirement_analysis/ai_models.py#L142-L200)

**章节来源**
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)

### 生成行为配置与前端集成
- 生成行为配置：GenerationConfig 支持默认输出模式（流式/完整）、是否启用自动评审、评审超时等
- 前端配置检查：RequirementAnalysisView.vue 调用 /requirement-analysis/config/check/ 检查模型/提示词/生成配置状态
- 生成流程：支持手动输入与文档上传两种入口，统一走 /testcase-generation/generate/，前端根据输出模式选择 SSE 或轮询

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "API封装"
participant CFG as "配置检查"
participant GEN as "生成任务"
FE->>API : "GET /requirement-analysis/config/check/"
API->>CFG : "检查配置状态"
CFG-->>API : "返回配置状态"
API-->>FE : "显示配置引导/启用生成"
FE->>API : "POST /requirement-analysis/testcase-generation/generate/"
API->>GEN : "创建任务并返回任务ID"
GEN-->>FE : "SSE/轮询进度与结果"
```

**图表来源**
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:479-532](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L479-L532)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:722-800](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L722-L800)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)

**章节来源**
- [apps/requirement_analysis/serializers.py:277-289](file://apps/requirement_analysis/serializers.py#L277-L289)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:479-532](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L479-L532)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:722-800](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L722-L800)

## 依赖关系分析
- 模块内依赖：views 依赖 services 与 models；services 依赖 models、DocumentProcessor、AdvancedTestRequirementAnalyzer、AIModelService
- 前后端依赖：前端通过 requirement-analysis.js 调用后端 API；前端视图负责配置检查与生成流程控制
- 外部依赖：httpx（异步 HTTP 客户端）、PyPDF2/docx（文档解析）、Django REST Framework（视图与序列化）

```mermaid
graph LR
FE["frontend/src/views/requirement-analysis/RequirementAnalysisView.vue"] --> API["frontend/src/api/requirement-analysis.js"]
API --> VIEWS["apps/requirement_analysis/views.py"]
VIEWS --> SERVICES["apps/requirement_analysis/services.py"]
SERVICES --> MODELS["apps/requirement_analysis/models.py"]
SERVICES --> ADV["apps/requirement_analysis/advanced_analyzer.py"]
SERVICES --> AI["apps/requirement_analysis/ai_models.py"]
MODELS --> DB["数据库迁移<br/>migrations/0001_initial.py"]
```

**图表来源**
- [apps/requirement_analysis/views.py:34-47](file://apps/requirement_analysis/views.py#L34-L47)
- [apps/requirement_analysis/services.py:22-24](file://apps/requirement_analysis/services.py#L22-L24)
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/advanced_analyzer.py:17-70](file://apps/requirement_analysis/advanced_analyzer.py#L17-L70)
- [apps/requirement_analysis/ai_models.py:18-136](file://apps/requirement_analysis/ai_models.py#L18-L136)
- [apps/requirement_analysis/migrations/0001_initial.py:15-210](file://apps/requirement_analysis/migrations/0001_initial.py#L15-L210)

**章节来源**
- [apps/requirement_analysis/views.py:34-47](file://apps/requirement_analysis/views.py#L34-L47)
- [apps/requirement_analysis/services.py:22-24](file://apps/requirement_analysis/services.py#L22-L24)

## 性能考虑
- 文档解析：PDF/DOCX/TXT/MD 文本提取在服务层集中处理，避免重复解析
- AI 调用：统一使用 httpx 异步客户端，禁用 HTTP/2，设置较长读取超时，适配大文档生成
- 流式输出：支持实时续写与回调保存，减少一次性大响应带来的内存压力
- 任务调度：AnalysisTask 记录任务状态与进度，便于异步处理与状态追踪
- 前端优化：SSE 连接直连后端，避免代理层额外开销；轮询降级策略保障稳定性

[本节为通用指导，无需特定文件引用]

## 故障排除指南
- 文档类型不支持：确认文件扩展名与类型映射，必要时在序列化器中补充类型判断
- 文本提取失败：检查 PDF/DOCX/TXT 解析库是否安装，查看日志中的异常信息
- AI 模型调用失败：核对 API Key、Base URL、模型名称与参数；关注超时与 HTTP 状态码
- 生成任务卡住：检查 AnalysisTask 状态与进度，确认是否因模型返回 finish_reason='length' 导致续写未触发
- 前端无法获取进度：确认 SSE URL 与 Cookie 设置，检查 EventSource 连接状态

**章节来源**
- [apps/requirement_analysis/ai_models.py:142-200](file://apps/requirement_analysis/ai_models.py#L142-L200)
- [apps/requirement_analysis/services.py:357-430](file://apps/requirement_analysis/services.py#L357-L430)
- [apps/requirement_analysis/views.py:562-572](file://apps/requirement_analysis/views.py#L562-L572)

## 结论
AI 需求分析模块通过清晰的数据模型、完善的文档处理与高级分析算法、统一的 AI 模型服务与前端集成，实现了从需求文档到结构化业务需求与测试用例的自动化闭环。模块具备良好的扩展性与可维护性，支持多模型接入与配置管理，适用于企业级测试管理平台的智能化升级。

[本节为总结，无需特定文件引用]

## 附录

### API 接口说明
- 文档上传与分析
  - POST /api/requirement-analysis/documents/：上传文档（支持 PDF/DOCX/TXT/MD）
  - POST /api/requirement-analysis/upload-and-analyze/：上传并立即开始分析
  - POST /api/requirement-analysis/analyze-text/：直接分析文本内容
  - GET /api/requirement-analysis/documents/{id}/extract_text/：提取文档文本
  - POST /api/requirement-analysis/documents/{id}/analyze/：触发分析（同步/异步）
- 生成任务
  - POST /api/requirement-analysis/testcase-generation/generate/：创建生成任务并返回任务ID
  - GET /api/requirement-analysis/testcase-generation/{task_id}/stream_progress/：SSE 流式进度
  - GET /api/requirement-analysis/testcase-generation/{task_id}/progress/：轮询进度
- 配置检查
  - GET /api/requirement-analysis/config/check/：检查 AI 模型/提示词/生成配置状态

**章节来源**
- [apps/requirement_analysis/urls.py:1-40](file://apps/requirement_analysis/urls.py#L1-L40)
- [apps/requirement_analysis/views.py:580-765](file://apps/requirement_analysis/views.py#L580-L765)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)

### 配置参数
- AI 模型配置（AIModelConfig）
  - model_type：模型类型（DeepSeek/Qwen/SiliconFlow/Other）
  - role：角色（writer/reviewer/browser_use_text）
  - base_url：API 基础 URL
  - model_name：模型名称
  - max_tokens/temperature/top_p：生成参数
  - is_active：是否启用
- 提示词配置（PromptConfig）
  - prompt_type：提示词类型（writer/reviewer）
  - content：提示词内容
  - is_active：是否启用
- 生成行为配置（GenerationConfig）
  - default_output_mode：默认输出模式（stream/complete）
  - enable_auto_review：是否启用自动评审
  - review_timeout：评审超时时间（秒）

**章节来源**
- [apps/requirement_analysis/ai_models.py:18-50](file://apps/requirement_analysis/ai_models.py#L18-L50)
- [apps/requirement_analysis/serializers.py:159-200](file://apps/requirement_analysis/serializers.py#L159-L200)
- [apps/requirement_analysis/serializers.py:202-227](file://apps/requirement_analysis/serializers.py#L202-L227)
- [apps/requirement_analysis/serializers.py:277-289](file://apps/requirement_analysis/serializers.py#L277-L289)

### 使用示例
- 手动输入需求：在前端填写标题与描述，点击“生成”，后端创建任务并返回任务ID
- 文档上传：选择 PDF/DOCX/TXT/MD 文件，填写文档标题与关联项目，点击“生成”，后端提取文本并分析
- 配置检查：首次进入页面自动检查配置状态，若缺失或未启用，弹出引导窗口

**章节来源**
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:660-720](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L660-L720)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:479-532](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L479-L532)