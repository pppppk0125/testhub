# AI 需求分析模块

<cite>
**本文档引用的文件**
- [apps/requirement_analysis/models.py](file://apps/requirement_analysis/models.py)
- [apps/requirement_analysis/services.py](file://apps/requirement_analysis/services.py)
- [apps/requirement_analysis/views.py](file://apps/requirement_analysis/views.py)
- [apps/requirement_analysis/advanced_analyzer.py](file://apps/requirement_analysis/advanced_analyzer.py)
- [apps/requirement_analysis/ai_models.py](file://apps/requirement_analysis/ai_models.py)
- [apps/requirement_analysis/urls.py](file://apps/requirement_analysis/urls.py)
- [apps/requirement_analysis/serializers.py](file://apps/requirement_analysis/serializers.py)
- [apps/requirement_analysis/tests.py](file://apps/requirement_analysis/tests.py)
- [apps/requirement_analysis/admin.py](file://apps/requirement_analysis/admin.py)
- [frontend/src/api/requirement-analysis.js](file://frontend/src/api/requirement-analysis.js)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue)
- [frontend/src/views/requirement-analysis/TaskDetail.vue](file://frontend/src/views/requirement-analysis/TaskDetail.vue)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介

AI 需求分析模块是一个基于人工智能技术的智能需求处理系统，旨在自动化文档需求分析、测试用例生成和评审流程。该模块支持多种文档格式（PDF、Word、TXT、Markdown），通过先进的自然语言处理技术和多模态AI分析，为软件测试团队提供智能化的需求理解和测试用例自动生成能力。

该系统的核心价值在于：
- **多格式文档支持**：统一处理PDF、Word、TXT、Markdown等多种文档格式
- **智能需求提取**：基于NLP技术自动识别业务需求、功能点和测试场景
- **自动化测试用例生成**：根据需求自动生成高质量的测试用例
- **多AI提供商集成**：支持DeepSeek、通义千问、硅基流动等多家AI服务提供商
- **可视化工作流**：提供完整的前端界面，支持实时进度跟踪和结果展示

## 项目结构

AI 需求分析模块采用Django应用的标准组织方式，主要包含以下核心目录和文件：

```mermaid
graph TB
subgraph "后端模块"
A[apps/requirement_analysis/] --> B[models.py<br/>数据模型]
A --> C[services.py<br/>业务服务]
A --> D[views.py<br/>API视图]
A --> E[advanced_analyzer.py<br/>高级分析器]
A --> F[ai_models.py<br/>AI模型配置]
A --> G[urls.py<br/>路由配置]
A --> H[serializers.py<br/>序列化器]
A --> I[tests.py<br/>测试用例]
A --> J[admin.py<br/>后台管理]
end
subgraph "前端模块"
K[frontend/src/views/requirement-analysis/] --> L[RequirementAnalysisView.vue<br/>主界面]
K --> M[TaskDetail.vue<br/>任务详情]
K --> N[requirement-analysis.js<br/>API封装]
end
subgraph "配置文件"
O[backend/settings.py<br/>系统设置]
P[apps/requirement_analysis/apps.py<br/>应用配置]
end
A --> K
A --> O
A --> P
```

**图表来源**
- [apps/requirement_analysis/models.py:1-1215](file://apps/requirement_analysis/models.py#L1-L1215)
- [apps/requirement_analysis/views.py:1-3159](file://apps/requirement_analysis/views.py#L1-L3159)

**章节来源**
- [apps/requirement_analysis/models.py:1-1215](file://apps/requirement_analysis/models.py#L1-L1215)
- [apps/requirement_analysis/views.py:1-3159](file://apps/requirement_analysis/views.py#L1-L3159)

## 核心组件

### 数据模型体系

AI 需求分析模块采用三层数据模型设计，从文档到需求再到测试用例形成完整的分析链条：

```mermaid
classDiagram
class RequirementDocument {
+CharField title
+FileField file
+CharField document_type
+CharField status
+ForeignKey uploaded_by
+ForeignKey project
+TextField extracted_text
+DateTimeField created_at
}
class RequirementAnalysis {
+OneToOneField document
+TextField analysis_report
+PositiveIntegerField requirements_count
+FloatField analysis_time
+DateTimeField created_at
}
class BusinessRequirement {
+CharField requirement_id
+CharField requirement_name
+CharField requirement_type
+ForeignKey parent_requirement
+CharField module
+CharField requirement_level
+CharField reviewer
+PositiveIntegerField estimated_hours
+TextField description
+TextField acceptance_criteria
+DateTimeField created_at
}
class GeneratedTestCase {
+CharField case_id
+CharField title
+CharField priority
+TextField precondition
+TextField test_steps
+TextField expected_result
+CharField status
+CharField generated_by_ai
+CharField reviewed_by_ai
+TextField review_comments
+DateTimeField created_at
}
RequirementDocument --> RequirementAnalysis : "一对一关联"
RequirementAnalysis --> BusinessRequirement : "一对多关联"
BusinessRequirement --> GeneratedTestCase : "一对多关联"
```

**图表来源**
- [apps/requirement_analysis/models.py:14-160](file://apps/requirement_analysis/models.py#L14-L160)

### AI模型配置系统

系统支持多种AI提供商的统一配置管理：

```mermaid
classDiagram
class AIModelConfig {
+CharField name
+CharField model_type
+CharField role
+CharField api_key
+URLField base_url
+CharField model_name
+IntegerField max_tokens
+FloatField temperature
+FloatField top_p
+Boolean is_active
+ForeignKey created_by
+DateTimeField created_at
}
class PromptConfig {
+CharField name
+CharField prompt_type
+TextField content
+Boolean is_active
+ForeignKey created_by
+DateTimeField created_at
}
class TestCaseGenerationTask {
+CharField task_id
+CharField title
+TextField requirement_text
+CharField status
+IntegerField progress
+ForeignKey writer_model_config
+ForeignKey reviewer_model_config
+ForeignKey writer_prompt_config
+ForeignKey reviewer_prompt_config
+TextField generated_test_cases
+TextField review_feedback
+TextField final_test_cases
+DateTimeField created_at
}
AIModelConfig --> TestCaseGenerationTask : "编写模型"
PromptConfig --> TestCaseGenerationTask : "编写提示词"
```

**图表来源**
- [apps/requirement_analysis/models.py:199-417](file://apps/requirement_analysis/models.py#L199-L417)

**章节来源**
- [apps/requirement_analysis/models.py:14-417](file://apps/requirement_analysis/models.py#L14-L417)

## 架构概览

AI 需求分析模块采用分层架构设计，从前端界面到后端服务再到AI分析器形成完整的处理流水线：

```mermaid
graph TB
subgraph "前端层"
A[RequirementAnalysisView.vue<br/>主界面] --> B[TaskDetail.vue<br/>任务详情]
A --> C[requirement-analysis.js<br/>API封装]
end
subgraph "API层"
D[RequirementDocumentViewSet<br/>文档管理] --> E[RequirementAnalysisViewSet<br/>分析管理]
D --> F[BusinessRequirementViewSet<br/>需求管理]
D --> G[GeneratedTestCaseViewSet<br/>用例管理]
D --> H[AnalysisTaskViewSet<br/>任务管理]
end
subgraph "服务层"
I[DocumentProcessor<br/>文档处理] --> J[AIService<br/>AI服务]
J --> K[AdvancedTestRequirementAnalyzer<br/>高级分析器]
end
subgraph "数据层"
L[RequirementDocument] --> M[RequirementAnalysis]
M --> N[BusinessRequirement]
N --> O[GeneratedTestCase]
end
subgraph "AI集成"
P[DeepSeek API] --> Q[通义千问 API]
R[硅基流动 API] --> S[其他AI提供商]
end
A --> D
D --> I
I --> J
J --> K
K --> L
```

**图表来源**
- [apps/requirement_analysis/views.py:52-800](file://apps/requirement_analysis/views.py#L52-L800)
- [apps/requirement_analysis/services.py:27-488](file://apps/requirement_analysis/services.py#L27-L488)

**章节来源**
- [apps/requirement_analysis/views.py:52-800](file://apps/requirement_analysis/views.py#L52-L800)
- [apps/requirement_analysis/services.py:27-488](file://apps/requirement_analysis/services.py#L27-L488)

## 详细组件分析

### 文档处理与内容提取

系统支持多种文档格式的自动识别和内容提取，采用统一的处理接口：

```mermaid
flowchart TD
A[文档上传] --> B{文档类型识别}
B --> |PDF| C[PDF处理流程]
B --> |DOCX| D[Word处理流程]
B --> |TXT| E[TXT处理流程]
B --> |MD| F[Markdown处理流程]
C --> G[PyPDF2提取文本]
D --> H[python-docx提取文本]
E --> I[UTF-8解码]
F --> J[UTF-8解码]
G --> K[文本清洗]
H --> K
I --> K
J --> K
K --> L[提取结果存储]
subgraph "错误处理"
M[UnicodeDecodeError] --> N[GBK解码尝试]
N --> O[错误信息返回]
end
K -.-> M
```

**图表来源**
- [apps/requirement_analysis/services.py:27-89](file://apps/requirement_analysis/services.py#L27-L89)

#### PDF文档处理
PDF处理采用PyPDF2库进行文本提取，支持多页文档的连续处理和错误恢复机制。

#### Word文档处理  
Word文档处理使用python-docx库，能够正确提取段落文本并保持原有的文本结构。

#### 文本文件处理
TXT和Markdown文件采用UTF-8编码处理，同时提供GBK编码的降级方案以应对不同编码格式的文件。

**章节来源**
- [apps/requirement_analysis/services.py:27-89](file://apps/requirement_analysis/services.py#L27-L89)

### 高级需求分析引擎

系统内置了先进的需求分析引擎，能够智能识别业务需求、功能模块和测试场景：

```mermaid
sequenceDiagram
participant U as 用户
participant V as 视图层
participant S as 服务层
participant A as 高级分析器
participant AI as AI模型
U->>V : 提交需求文档
V->>S : 调用分析服务
S->>A : 执行高级分析
A->>A : 文档预处理
A->>A : 需求提取
A->>A : 结构化处理
A->>AI : 质量评估
AI-->>A : 评估结果
A->>AI : 风险分析
AI-->>A : 分析结果
A-->>S : 完整报告
S-->>V : 返回分析结果
V-->>U : 展示分析报告
```

**图表来源**
- [apps/requirement_analysis/advanced_analyzer.py:29-74](file://apps/requirement_analysis/advanced_analyzer.py#L29-L74)

#### 文档预处理
高级分析器首先对输入文档进行预处理，包括文本清理、换行规范化和关键信息提取。

#### 需求识别与分类
系统能够智能识别不同类型的需求，包括功能需求、非功能需求、业务流程等，并进行自动分类。

#### 测试场景生成
基于识别的需求，系统自动生成相应的测试场景和测试点，确保测试覆盖的全面性。

**章节来源**
- [apps/requirement_analysis/advanced_analyzer.py:29-74](file://apps/requirement_analysis/advanced_analyzer.py#L29-L74)

### AI模型服务集成

系统提供了统一的AI模型服务接口，支持多家AI提供商的无缝集成：

```mermaid
classDiagram
class AIModelService {
+call_openai_compatible_api(config, messages) Dict
+call_deepseek_api(config, messages) Dict
+call_qwen_api(config, messages) Dict
+generate_test_cases(task) str
+review_test_cases(task, test_cases) str
}
class AIModelConfig {
+MODEL_CHOICES
+ROLE_CHOICES
+CharField api_key
+URLField base_url
+CharField model_name
+IntegerField max_tokens
+FloatField temperature
+FloatField top_p
}
class TestCaseGenerationTask {
+generate_test_cases_stream(callback) str
+call_openai_compatible_api_stream(callback) AsyncIterator
}
AIModelService --> AIModelConfig : "使用配置"
AIModelService --> TestCaseGenerationTask : "生成用例"
```

**图表来源**
- [apps/requirement_analysis/models.py:419-807](file://apps/requirement_analysis/models.py#L419-L807)

#### OpenAI兼容API调用
系统实现了OpenAI兼容的API调用机制，支持流式和非流式两种调用模式。

#### 多提供商支持
通过统一的接口抽象，系统可以轻松集成DeepSeek、通义千问、硅基流动等多家AI提供商。

#### 流式生成支持
高级的流式生成机制支持实时进度反馈和内容增量输出，提升用户体验。

**章节来源**
- [apps/requirement_analysis/models.py:419-807](file://apps/requirement_analysis/models.py#L419-L807)

### 测试用例生成与评审

系统实现了完整的测试用例生成和评审流程，确保生成用例的质量和实用性：

```mermaid
flowchart TD
A[需求分析完成] --> B[测试用例生成任务]
B --> C[编写模型处理]
C --> D[生成初始用例]
D --> E{是否启用评审}
E --> |是| F[评审模型处理]
E --> |否| G[直接完成]
F --> H[生成评审反馈]
H --> I[用例改进]
I --> J[最终版本生成]
G --> K[保存用例]
J --> K
K --> L[状态更新]
L --> M[通知用户]
```

**图表来源**
- [apps/requirement_analysis/views.py:349-432](file://apps/requirement_analysis/views.py#L349-L432)

#### 智能用例生成
基于需求分析结果，系统自动生成结构化的测试用例，包括前置条件、测试步骤和预期结果。

#### 自动评审机制
可选的自动评审功能能够对生成的测试用例进行质量评估，识别潜在问题并提供改进建议。

#### 用例管理
完整的用例生命周期管理，包括用例的查看、编辑、采纳和弃用等操作。

**章节来源**
- [apps/requirement_analysis/views.py:349-432](file://apps/requirement_analysis/views.py#L349-L432)

### AnalysisTask 任务模型详解

AnalysisTask模型是整个分析流程的核心，负责跟踪任务状态和进度：

```mermaid
stateDiagram-v2
[*] --> Pending : 创建任务
Pending --> Running : 开始分析
Running --> Completed : 分析完成
Running --> Failed : 分析失败
Completed --> [*]
Failed --> [*]
note right of Pending
任务创建
状态 : pending
进度 : 0%
end note
note right of Running
文档处理
状态 : running
进度 : 10-100%
end note
note right of Completed
分析完成
状态 : completed
进度 : 100%
end note
note right of Failed
分析失败
状态 : failed
错误信息 : error_message
end note
```

**图表来源**
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)

#### 任务状态管理
AnalysisTask模型提供了完整的任务状态管理机制，支持从创建到完成的全生命周期跟踪。

#### 进度跟踪机制
通过progress字段和定时轮询，系统能够实时跟踪分析进度并向用户反馈。

#### 错误处理
完善的错误处理机制，包括错误信息记录、状态更新和异常恢复。

**章节来源**
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)

## 依赖关系分析

AI 需求分析模块的依赖关系呈现清晰的层次化结构：

```mermaid
graph TB
subgraph "外部依赖"
A[Django Framework]
B[PyPDF2]
C[python-docx]
D[httpx]
E[asyncio]
F[json]
G[logging]
end
subgraph "内部模块"
H[requirement_analysis.models]
I[requirement_analysis.services]
J[requirement_analysis.views]
K[requirement_analysis.advanced_analyzer]
L[requirement_analysis.ai_models]
end
subgraph "前端模块"
M[RequirementAnalysisView.vue]
N[TaskDetail.vue]
O[requirement-analysis.js]
end
A --> H
A --> I
A --> J
B --> I
C --> I
D --> L
E --> L
F --> H
G --> H
H --> I
I --> J
J --> K
K --> L
M --> O
N --> O
O --> J
```

**图表来源**
- [apps/requirement_analysis/services.py:1-25](file://apps/requirement_analysis/services.py#L1-L25)
- [apps/requirement_analysis/ai_models.py:6-15](file://apps/requirement_analysis/ai_models.py#L6-L15)

### 核心依赖库

系统的关键依赖包括：
- **Django**: Web框架和ORM支持
- **PyPDF2**: PDF文档处理
- **python-docx**: Word文档处理
- **httpx**: 异步HTTP客户端
- **asyncio**: 异步编程支持

### 内部模块耦合

模块间的依赖关系遵循单一职责原则：
- models层提供数据结构定义
- services层实现业务逻辑
- views层处理HTTP请求
- advanced_analyzer层提供高级分析能力
- ai_models层管理AI配置

**章节来源**
- [apps/requirement_analysis/services.py:1-25](file://apps/requirement_analysis/services.py#L1-L25)
- [apps/requirement_analysis/ai_models.py:6-15](file://apps/requirement_analysis/ai_models.py#L6-L15)

## 性能考虑

AI 需求分析模块在设计时充分考虑了性能优化和可扩展性：

### 异步处理机制
系统广泛采用异步编程模式，特别是在AI模型调用和文档处理方面：

```mermaid
sequenceDiagram
participant Client as 客户端
participant API as API接口
participant Async as 异步处理
participant AI as AI模型
Client->>API : 请求分析
API->>Async : 创建异步任务
Async->>Async : 非阻塞处理
Async->>AI : 异步调用
AI-->>Async : 异步响应
Async-->>API : 处理完成
API-->>Client : 返回结果
```

### 缓存策略
- **文档内容缓存**: 提取的文档内容进行持久化存储
- **AI响应缓存**: 对于重复的分析请求提供缓存机制
- **配置缓存**: AI模型配置和提示词配置的内存缓存

### 超时和重试机制
- **HTTP超时**: 设置合理的连接和读取超时时间
- **AI调用重试**: 对于临时性错误提供自动重试机制
- **任务超时**: 分析任务设置最大执行时间限制

## 故障排除指南

### 常见问题及解决方案

#### 文档格式支持问题
**问题**: 上传的文档无法正确解析
**解决方案**: 
1. 检查文档格式是否在支持列表内
2. 验证文档编码格式
3. 确认文档完整性，避免损坏文件

#### AI模型连接失败
**问题**: AI模型调用返回错误
**解决方案**:
1. 检查API密钥配置是否正确
2. 验证Base URL格式和可达性
3. 确认网络连接和防火墙设置

#### 内存使用过高
**问题**: 处理大型文档时内存占用过高
**解决方案**:
1. 优化文档分块处理策略
2. 实施内存使用监控和限制
3. 考虑使用流式处理减少内存占用

### 日志和调试

系统提供了完善的日志记录机制，便于问题诊断和性能监控：

```mermaid
flowchart TD
A[错误发生] --> B[日志记录]
B --> C[错误详情]
C --> D[堆栈跟踪]
D --> E[上下文信息]
E --> F[解决方案建议]
G[性能问题] --> H[性能日志]
H --> I[执行时间]
I --> J[内存使用]
J --> K[资源监控]
```

**章节来源**
- [apps/requirement_analysis/models.py:419-521](file://apps/requirement_analysis/models.py#L419-L521)

## 结论

AI 需求分析模块通过先进的技术架构和完善的业务逻辑，为软件测试团队提供了智能化的需求处理解决方案。模块的主要优势包括：

1. **技术先进性**: 采用最新的AI技术和自然语言处理算法
2. **功能完整性**: 从文档处理到用例生成的全流程覆盖
3. **扩展性强**: 支持多家AI提供商和灵活的配置管理
4. **用户体验佳**: 提供直观的前端界面和实时进度反馈
5. **稳定性高**: 完善的错误处理和性能优化机制

该模块不仅能够显著提升需求分析和测试用例生成的效率，还为后续的测试执行和质量保证奠定了坚实的基础。随着AI技术的不断发展，该模块将继续演进，为用户提供更加智能化的测试支持。

## 附录

### API接口文档

#### 文档管理接口
- `POST /requirement-analysis/documents/` - 上传需求文档
- `POST /requirement-analysis/documents/{id}/analyze/` - 分析需求文档
- `GET /requirement-analysis/documents/{id}/extract_text/` - 提取文档文本

#### 需求分析接口
- `GET /requirement-analysis/analyses/{id}/requirements/` - 获取需求列表
- `POST /requirement-analysis/analyze-text/` - 分析文本内容

#### 测试用例接口
- `POST /requirement-analysis/test-case-generate/` - 生成测试用例
- `POST /requirement-analysis/test-case-review/` - 评审测试用例

### 配置选项

#### AI模型配置
- **模型类型**: 支持DeepSeek、通义千问、硅基流动等
- **角色配置**: 编写专家、评审专家
- **参数调优**: max_tokens、temperature、top_p等

#### 输出模式配置
- **实时流式输出**: 支持SSE实时进度反馈
- **完整输出**: 一次性返回完整结果
- **自动评审**: 可选的AI自动评审功能

### 前端组件说明

#### RequirementAnalysisView
主界面组件，提供文档上传、需求分析和用例生成的完整流程。

#### TaskDetail
任务详情组件，展示分析结果、测试用例列表和批量操作功能。

#### requirement-analysis.js
前端API封装，提供统一的接口调用和错误处理机制。