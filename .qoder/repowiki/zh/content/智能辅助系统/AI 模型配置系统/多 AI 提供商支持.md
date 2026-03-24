# 多 AI 提供商支持

<cite>
**本文引用的文件**
- [ai_models.py](file://apps/requirement_analysis/ai_models.py)
- [models.py](file://apps/requirement_analysis/models.py)
- [views_config.py](file://apps/ui_automation/views_config.py)
- [AIIntelligentModeConfig.vue](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue)
- [AIModelConfig.vue](file://frontend/src/views/requirement-analysis/AIModelConfig.vue)
- [settings.py](file://backend/settings.py)
- [views.py](file://apps/requirement_analysis/views.py)
- [问题排查指南.md](file://docs/问题排查指南.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本技术文档围绕“多 AI 提供商支持”模块展开，聚焦于 AIModelConfig 模型中 MODEL_CHOICES 的设计与扩展、统一的 OpenAI 兼容 API 调用封装、base_url 智能补全机制、以及前后端配置界面与连接测试流程。文档旨在帮助开发者与运维人员理解并正确配置 DeepSeek、通义千问、硅基流动、其他等提供商的接入方式，掌握 API 兼容性实现与最佳实践，并提供常见问题排查与连接测试方法。

## 项目结构
该模块横跨后端 Django 应用与前端 Vue 组件，涉及需求分析与 UI 自动化两个子系统：
- 后端核心：AI 模型配置与服务调用封装
- 前端配置界面：AI 模型配置与连接测试
- 配置与部署：Django 设置与 CORS/CSRF 等全局配置

```mermaid
graph TB
subgraph "前端"
FE_AIInt["AI智能模式配置界面<br/>AIIntelligentModeConfig.vue"]
FE_AIModel["需求分析AI模型配置界面<br/>AIModelConfig.vue"]
end
subgraph "后端"
RA_Models["需求分析模型与服务<br/>models.py / ai_models.py"]
UI_ConfigViews["UI自动化配置视图<br/>views_config.py"]
RA_Views["需求分析视图连接测试<br/>views.py"]
Settings["Django设置<br/>settings.py"]
end
FE_AIInt --> UI_ConfigViews
FE_AIModel --> RA_Models
RA_Models --> RA_Views
UI_ConfigViews --> RA_Models
Settings -. 影响API访问 .-> RA_Models
```

图表来源
- [AIIntelligentModeConfig.vue:1-1017](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L1-L1017)
- [AIModelConfig.vue:1-369](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L1-L369)
- [models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [ai_models.py:18-54](file://apps/requirement_analysis/ai_models.py#L18-L54)
- [views_config.py:1-530](file://apps/ui_automation/views_config.py#L1-L530)
- [views.py:967-996](file://apps/requirement_analysis/views.py#L967-L996)
- [settings.py:1-467](file://backend/settings.py#L1-L467)

章节来源
- [AIIntelligentModeConfig.vue:1-1017](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L1-L1017)
- [AIModelConfig.vue:1-369](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L1-L369)
- [models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [ai_models.py:18-54](file://apps/requirement_analysis/ai_models.py#L18-L54)
- [views_config.py:1-530](file://apps/ui_automation/views_config.py#L1-L530)
- [views.py:967-996](file://apps/requirement_analysis/views.py#L967-L996)
- [settings.py:1-467](file://backend/settings.py#L1-L467)

## 核心组件
- AIModelConfig 模型：定义提供商类型、角色、API Key、Base URL、模型名称、推理参数等字段；提供活跃配置查询。
- AIModelService：统一调用 OpenAI 兼容 API 的服务类，包含智能补全 base_url、错误处理、超时控制、流式与非流式两种调用方式。
- 前端配置界面：分别面向“AI智能模式”和“需求分析”的配置页面，提供提供商选择、模型名称、API Key、Base URL、连接测试等功能。
- UI 自动化配置视图：提供“测试连接”接口，支持在保存前或保存后对配置进行连通性校验。

章节来源
- [models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [AIIntelligentModeConfig.vue:92-109](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L92-L109)
- [AIModelConfig.vue:159-183](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L159-L183)
- [views_config.py:374-530](file://apps/ui_automation/views_config.py#L374-L530)

## 架构总览
统一的 OpenAI 兼容 API 调用链路如下：
- 前端提交配置或触发“测试连接”
- 后端视图层解析参数，必要时自动填充 base_url
- 服务层构造 OpenAI 兼容请求，智能补全 URL
- 发起异步 HTTP 请求，处理响应与异常
- 返回结果给前端或记录日志

```mermaid
sequenceDiagram
participant FE as "前端界面"
participant V as "后端视图"
participant S as "AIModelService"
participant API as "第三方AI提供商API"
FE->>V : 提交配置/测试连接
V->>V : 校验参数/自动填充base_url
V->>S : 调用call_openai_compatible_api(...)
S->>S : 智能补全base_url并构造请求
S->>API : POST /chat/completions
API-->>S : 返回JSON响应
S-->>V : 返回响应或抛出异常
V-->>FE : 成功/失败结果
```

图表来源
- [views_config.py:374-530](file://apps/ui_automation/views_config.py#L374-L530)
- [ai_models.py:422-521](file://apps/requirement_analysis/ai_models.py#L422-L521)
- [AIIntelligentModeConfig.vue:434-533](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L434-L533)

## 详细组件分析

### AIModelConfig 模型与 MODEL_CHOICES 设计
- 角色（role）：区分“测试用例编写专家”“测试评审专家”“Browser Use - 文本模式”等，同一角色仅允许一个活跃配置。
- 提供商类型（model_type）：支持 DeepSeek、通义千问、硅基流动、智谱、其他等；前端亦提供 openai、azure_openai、anthropic、google_gemini 等选项。
- 字段要点：API Key 可为空（后端视图层可自动填充默认 Base URL），Base URL 为 URL 类型，模型名称与推理参数可配置。

章节来源
- [models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [AIIntelligentModeConfig.vue:92-109](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L92-L109)
- [AIModelConfig.vue:159-183](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L159-L183)

### AIModelService：统一 OpenAI 兼容 API 调用
- 请求头：Authorization: Bearer {api_key}，Content-Type: application/json
- 请求体：包含 model、messages、max_tokens、temperature、top_p、stream 等参数
- base_url 智能补全：
  - 若不以 /chat/completions 结尾：若以 /v1 结尾则直接拼接 /chat/completions；否则默认拼接 /v1/chat/completions
  - 该逻辑兼容 DeepSeek、通义千问、硅基流动等不同提供商的 URL 风格
- 超时与错误处理：显式设置连接/读取/写入/连接池超时；捕获 HTTP 状态错误、超时与通用异常，记录日志并抛出带提供商名称的错误信息
- 流式与非流式：提供非流式与流式两种调用方式，流式支持自动续写（finish_reason=“length”时追加 user 指令继续生成）

```mermaid
flowchart TD
Start(["进入call_openai_compatible_api"]) --> Trim["去除base_url末尾斜杠"]
Trim --> CheckSuffix{"是否以/chat/completions结尾?"}
CheckSuffix --> |否| HasVersion{"是否以/vN结尾?"}
HasVersion --> |是| AddCC["拼接/chat/completions"]
HasVersion --> |否| AddV1["拼接/v1/chat/completions"]
CheckSuffix --> |是| UseURL["使用原URL"]
AddCC --> BuildReq["构建请求体"]
AddV1 --> BuildReq
UseURL --> BuildReq
BuildReq --> Send["发送HTTP请求(AsyncClient)"]
Send --> Resp{"状态码==200?"}
Resp --> |否| LogErr["记录错误并raise"]
Resp --> |是| Return["返回JSON响应"]
```

图表来源
- [ai_models.py:422-521](file://apps/requirement_analysis/ai_models.py#L422-L521)

章节来源
- [ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)

### base_url 智能补全机制
- 作用：自动补齐 /chat/completions 或 /v1/chat/completions，减少用户配置负担
- 逻辑：
  - 若以 /chat/completions 结尾：直接使用
  - 若以 /v1 结尾：拼接 /chat/completions
  - 否则：拼接 /v1/chat/completions
- 适用范围：DeepSeek、通义千问、硅基流动等均兼容该模式；若提供商 Base URL 已为根域名风格，也能正确拼接

章节来源
- [ai_models.py:456-471](file://apps/requirement_analysis/ai_models.py#L456-L471)
- [views_config.py:390-405](file://apps/ui_automation/views_config.py#L390-L405)

### 前端配置界面与连接测试
- AI智能模式配置界面（Browser Use - 文本模式）：
  - 提供提供商选择（openai、azure_openai、anthropic、google_gemini、deepseek、siliconflow、zhipu、other）
  - 自动填充 Base URL（如 openai→https://api.openai.com/v1）
  - 支持“测试连接”（保存前/保存后），超时时间较长（90秒）
- 需求分析AI模型配置界面：
  - 支持配置 max_tokens、temperature、top_p 等推理参数
  - 提供 Base URL 与模型名称输入

章节来源
- [AIIntelligentModeConfig.vue:92-109](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L92-L109)
- [AIIntelligentModeConfig.vue:226-236](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L226-L236)
- [AIIntelligentModeConfig.vue:434-533](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L434-L533)
- [AIModelConfig.vue:159-183](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L159-L183)

### 后端连接测试接口
- 支持两种场景：
  - 预览测试（保存前）：传入 provider、base_url、api_key、model_name
  - 已保存配置测试（保存后）：根据配置 ID 调用测试接口
- 自动填充 Base URL：若未提供 base_url，根据 provider 自动填充默认值
- 超时设置：连接超时60秒，读取超时900秒，适合大模型响应

章节来源
- [views_config.py:374-530](file://apps/ui_automation/views_config.py#L374-L530)

## 依赖分析
- 前端依赖：Element Plus、Vue i18n、axios（通过 utils/api.js）等
- 后端依赖：Django、DRF、httpx（异步HTTP客户端）、SimpleJWT（认证）
- CORS/CSRF：Django 设置中启用了 CORS 并针对开发/生产环境做了差异化配置
- 日志：统一配置到 logs 目录，便于定位问题

```mermaid
graph LR
FE["前端组件"] --> DRF["Django REST Framework"]
DRF --> Models["AI模型/服务"]
Models --> HTTPX["httpx(异步HTTP)"]
DRF --> Settings["Django设置(CORS/CSRF)"]
DRF --> Logs["日志系统"]
```

图表来源
- [settings.py:149-268](file://backend/settings.py#L149-L268)
- [ai_models.py:9-15](file://apps/requirement_analysis/ai_models.py#L9-L15)

章节来源
- [settings.py:149-268](file://backend/settings.py#L149-L268)
- [ai_models.py:9-15](file://apps/requirement_analysis/ai_models.py#L9-L15)

## 性能考虑
- 超时参数：连接/读取/写入/连接池超时均显式设置，避免默认超时导致请求失败
- HTTP/2：显式禁用 HTTP/2，提高兼容性
- 流式输出：支持流式调用，结合自动续写（finish_reason=“length”）提升长文本生成体验
- 异步调用：使用 httpx.AsyncClient，提升并发与稳定性

章节来源
- [ai_models.py:483-488](file://apps/requirement_analysis/ai_models.py#L483-L488)
- [ai_models.py:587-592](file://apps/requirement_analysis/ai_models.py#L587-L592)

## 故障排查指南
- 常见问题与解决思路
  - 连接超时：检查网络、代理、防火墙；确认 Base URL 与模型名称正确；适当增加 max_tokens 或降低温度
  - 401/403 认证失败：核对 API Key 是否正确、是否过期；确认 Authorization 头是否包含 Bearer
  - 404/422 请求路径错误：确认 base_url 是否以 /chat/completions 结尾或能被智能补全
  - CORS/CSRF：开发环境允许本地来源，生产环境需配置 CORS_ALLOWED_ORIGINS
  - 日志定位：查看 logs 目录中的 app.log 与 error.log
- 前端调试
  - 使用浏览器开发者工具 Network 标签查看具体错误响应
  - 使用“测试连接”按钮快速验证配置
- 后端调试
  - 使用 curl 或 DRF 测试接口，确认认证与路径
  - 查看后端日志，定位异常堆栈

章节来源
- [views_config.py:437-448](file://apps/ui_automation/views_config.py#L437-L448)
- [views_config.py:518-529](file://apps/ui_automation/views_config.py#L518-L529)
- [settings.py:217-268](file://backend/settings.py#L217-L268)
- [问题排查指南.md:1-107](file://docs/问题排查指南.md#L1-L107)

## 结论
本模块通过统一的 OpenAI 兼容 API 调用封装与智能 base_url 补全机制，实现了对多家 AI 提供商的无缝接入。前端提供了直观的配置界面与连接测试能力，后端则在错误处理、超时控制与日志记录方面提供了稳健保障。遵循本文的最佳实践与排障指南，可显著提升配置效率与系统稳定性。

## 附录

### 各提供商配置示例与最佳实践
- DeepSeek
  - Base URL：https://api.deepseek.com
  - 模型名称：根据提供商实际可用模型填写
  - 最佳实践：保持 Base URL 不以斜杠结尾；使用智能补全逻辑
- 通义千问（Qwen）
  - Base URL：根据提供商文档填写；若为空可由前端自动填充
  - 模型名称：如 qwen-plus、qwen-turbo
  - 最佳实践：开启流式输出以提升长文本生成体验
- 硅基流动（SiliconFlow）
  - Base URL：https://api.siliconflow.cn/v1
  - 模型名称：根据提供商实际可用模型填写
- 其他（Other）
  - Base URL：根据第三方提供商实际地址填写
  - 模型名称：与提供商一致
- OpenAI/Azure OpenAI/Anthropic/Google Gemini
  - 前端提供默认 Base URL 映射，可直接选择或手动填写
  - Azure OpenAI：需确保 Base URL 与 API 版本匹配

章节来源
- [AIIntelligentModeConfig.vue:226-236](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L226-L236)
- [views_config.py:390-405](file://apps/ui_automation/views_config.py#L390-L405)

### 关键配置项说明
- API Key：Bearer 认证所需密钥
- Base URL：API 根地址，支持智能补全
- 模型名称：与提供商一致
- 推理参数：max_tokens、temperature、top_p
- 角色与提供商类型：用于区分不同用途的配置

章节来源
- [models.py:215-227](file://apps/requirement_analysis/models.py#L215-L227)
- [AIModelConfig.vue:185-220](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L185-L220)