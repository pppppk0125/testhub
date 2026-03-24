# UI 自动化数据模型

<cite>
**本文档引用的文件**
- [apps/ui_automation/models.py](file://apps/ui_automation/models.py)
- [apps/ui_automation/migrations/0001_initial.py](file://apps/ui_automation/migrations/0001_initial.py)
- [apps/ui_automation/migrations/0002_initial.py](file://apps/ui_automation/migrations/0002_initial.py)
- [apps/ui_automation/ai_base.py](file://apps/ui_automation/ai_base.py)
- [apps/ui_automation/ai_agent.py](file://apps/ui_automation/ai_agent.py)
- [apps/core/models.py](file://apps/core/models.py)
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

## 简介

本文件为 UI 自动化平台的数据模型设计文档，深入解释了 UI 自动化测试相关的核心数据模型设计，包括元素管理、页面对象、测试脚本、执行记录等模块的表结构设计。文档详细说明了元素库与页面对象之间的关联关系，包括层级结构、继承关系等复杂关联的设计实现。同时解释了测试执行模型的设计，包括执行状态跟踪、结果存储、日志管理等功能的数据库实现。还提供了 AI 智能模式相关数据模型的设计说明，包括智能生成记录、执行优化数据等特殊字段的设计考虑。

## 项目结构

UI 自动化平台采用 Django 框架，数据模型主要集中在 `apps/ui_automation/models.py` 文件中，涵盖了完整的 UI 自动化测试生命周期管理：

```mermaid
graph TB
subgraph "UI自动化应用"
A[UiProject<br/>项目管理]
B[Element<br/>元素管理]
C[TestScript<br/>测试脚本]
D[PageObject<br/>页面对象]
E[TestSuite<br/>测试套件]
F[TestExecution<br/>执行记录]
G[AICase<br/>AI测试用例]
H[AIExecutionRecord<br/>AI执行记录]
end
subgraph "辅助模块"
I[LocatorStrategy<br/>定位策略]
J[ElementGroup<br/>元素分组]
K[TestCase<br/>测试用例]
L[Screenshot<br/>截图管理]
M[OperationRecord<br/>操作记录]
end
A --> B
A --> C
A --> D
A --> E
A --> F
A --> G
A --> H
B --> I
B --> J
C --> E
D --> B
E --> F
F --> L
G --> H
```

**图表来源**
- [apps/ui_automation/models.py:9-1059](file://apps/ui_automation/models.py#L9-L1059)

**章节来源**
- [apps/ui_automation/models.py:1-1059](file://apps/ui_automation/models.py#L1-L1059)

## 核心组件

UI 自动化平台的核心数据模型围绕以下几个关键组件构建：

### 1. 项目管理模型
- **UiProject**: 项目基本信息、状态管理、团队成员管理
- **UiScheduledTask**: 定时任务管理，支持 Cron 表达式和固定间隔
- **UiNotificationLog**: 通知日志管理，支持多种通知渠道

### 2. 元素管理模型
- **Element**: UI 元素定义，支持多种元素类型和定位策略
- **ElementGroup**: 元素分组管理，支持层级结构
- **LocatorStrategy**: 定位策略定义，支持主备定位器

### 3. 页面对象模型
- **PageObject**: 页面对象定义，支持代码生成
- **PageObjectElement**: 页面对象与元素的关联关系

### 4. 测试脚本模型
- **TestScript**: 测试脚本管理，支持多种脚本类型
- **ScriptStep**: 脚本步骤定义
- **ScriptElementUsage**: 脚本元素使用记录

### 5. 测试套件模型
- **TestSuite**: 测试套件管理
- **TestSuiteScript**: 套件与脚本的关联
- **TestSuiteTestCase**: 套件与用例的关联

### 6. 执行记录模型
- **TestExecution**: 测试执行记录
- **TestCaseExecution**: 单个用例执行记录
- **Screenshot**: 截图管理

### 7. AI智能模式模型
- **AICase**: AI 测试用例定义
- **AIExecutionRecord**: AI 执行记录，支持 GIF 录制和步骤跟踪

**章节来源**
- [apps/ui_automation/models.py:9-1059](file://apps/ui_automation/models.py#L9-L1059)

## 架构概览

UI 自动化平台采用分层架构设计，各模型之间通过外键关系建立清晰的关联：

```mermaid
erDiagram
UI_PROJECTS ||--o{ UI_ELEMENTS : "包含"
UI_PROJECTS ||--o{ UI_TEST_SCRIPTS : "包含"
UI_PROJECTS ||--o{ UI_PAGE_OBJECTS : "包含"
UI_PROJECTS ||--o{ UI_TEST_SUITES : "包含"
UI_PROJECTS ||--o{ UI_TEST_CASES : "包含"
UI_PROJECTS ||--o{ UI_AI_CASES : "包含"
UI_ELEMENTS ||--|| LOCATOR_STRATEGIES : "使用"
UI_ELEMENTS ||--o{ UI_ELEMENT_GROUPS : "属于"
UI_ELEMENTS ||--o{ UI_PAGE_OBJECT_ELEMENTS : "关联"
UI_ELEMENTS ||--o{ UI_SCRIPT_ELEMENT_USAGES : "使用"
UI_PAGE_OBJECTS ||--o{ UI_PAGE_OBJECT_ELEMENTS : "包含"
UI_TEST_SUITES ||--o{ UI_TEST_SUITE_SCRIPTS : "包含"
UI_TEST_SUITES ||--o{ UI_TEST_SUITE_TEST_CASES : "包含"
UI_TEST_SCRIPTS ||--o{ UI_SCRIPT_STEPS : "包含"
UI_TEST_EXECUTIONS ||--o{ UI_SCREENSHOTS : "包含"
UI_AI_EXECUTION_RECORDS ||--|| UI_AI_CASES : "关联"
```

**图表来源**
- [apps/ui_automation/models.py:9-1059](file://apps/ui_automation/models.py#L9-L1059)

**章节来源**
- [apps/ui_automation/models.py:9-1059](file://apps/ui_automation/models.py#L9-L1059)

## 详细组件分析

### 元素管理模型分析

元素管理是 UI 自动化的核心，设计了完整的元素生命周期管理：

```mermaid
classDiagram
class Element {
+BigInteger id
+String name
+String description
+String element_type
+ForeignKey project
+ForeignKey group
+ForeignKey locator_strategy
+String locator_value
+JSON backup_locators
+String page
+String component_name
+Boolean is_unique
+Integer wait_timeout
+Boolean is_visible
+Boolean is_enabled
+Boolean force_action
+Integer usage_count
+DateTime last_validated
+String validation_status
+String validation_message
+DateTime created_at
+DateTime updated_at
}
class ElementGroup {
+BigInteger id
+String name
+String description
+ForeignKey project
+ForeignKey parent_group
+Integer order
+DateTime created_at
+DateTime updated_at
}
class LocatorStrategy {
+BigInteger id
+String name
+String description
}
class PageObjectElement {
+BigInteger id
+ForeignKey page_object
+ForeignKey element
+String method_name
+Boolean is_property
+Integer order
+DateTime created_at
}
ElementGroup --> ElementGroup : "父子关系"
Element --> ElementGroup : "属于"
Element --> LocatorStrategy : "使用"
PageObjectElement --> Element : "关联"
PageObjectElement --> PageObject : "属于"
```

**图表来源**
- [apps/ui_automation/models.py:72-316](file://apps/ui_automation/models.py#L72-L316)

元素管理的关键特性：
- **多元素类型支持**: 支持输入框、按钮、链接、下拉框、复选框、单选框、文本、图片、容器、表格、表单、弹窗等
- **定位策略灵活性**: 支持主定位器和备用定位器，提高元素识别的稳定性
- **层级结构管理**: ElementGroup 支持树形层级结构，便于元素分类管理
- **使用统计**: 自动记录元素使用次数和最后使用时间

**章节来源**
- [apps/ui_automation/models.py:72-174](file://apps/ui_automation/models.py#L72-L174)
- [apps/ui_automation/models.py:52-69](file://apps/ui_automation/models.py#L52-L69)
- [apps/ui_automation/models.py:38-49](file://apps/ui_automation/models.py#L38-L49)

### 页面对象模型分析

页面对象模型实现了页面元素的封装和抽象：

```mermaid
classDiagram
class PageObject {
+BigInteger id
+String name
+String class_name
+String url_pattern
+ForeignKey project
+String description
+TextField template_code
+ForeignKey created_by
+DateTime created_at
+DateTime updated_at
}
class PageObjectElement {
+BigInteger id
+ForeignKey page_object
+ForeignKey element
+String method_name
+Boolean is_property
+Integer order
+DateTime created_at
}
class TestScript {
+BigInteger id
+String name
+String description
+String script_type
+TextField content
+String language
+String framework
+ForeignKey project
+DateTime created_at
+DateTime updated_at
}
class ScriptStep {
+BigInteger id
+ForeignKey script
+Integer step_order
+String action_type
+ForeignKey target_element
+ForeignKey page_object
+JSON action_params
+String description
+String expected_result
+Integer wait_before
+Integer wait_after
+Integer retry_count
+DateTime created_at
+DateTime updated_at
}
PageObject --> PageObjectElement : "包含"
PageObjectElement --> Element : "关联"
TestScript --> ScriptStep : "包含"
ScriptStep --> Element : "使用"
ScriptStep --> PageObject : "使用"
```

**图表来源**
- [apps/ui_automation/models.py:214-364](file://apps/ui_automation/models.py#L214-L364)

页面对象模型的设计优势：
- **代码生成**: 自动生成 JavaScript 和 Python 页面对象代码
- **方法属性分离**: 支持将元素作为属性或方法使用
- **灵活的页面对象**: 支持 URL 模式匹配和页面对象组合

**章节来源**
- [apps/ui_automation/models.py:214-296](file://apps/ui_automation/models.py#L214-L296)
- [apps/ui_automation/models.py:298-364](file://apps/ui_automation/models.py#L298-L364)

### 测试执行模型分析

测试执行模型提供了完整的测试生命周期管理：

```mermaid
sequenceDiagram
participant User as 用户
participant TestExecution as TestExecution
participant TestSuite as TestSuite
participant TestScript as TestScript
participant TestCase as TestCase
participant Screenshot as Screenshot
User->>TestExecution : 创建执行记录
TestExecution->>TestSuite : 关联测试套件
TestExecution->>TestScript : 关联测试脚本
TestExecution->>TestCase : 关联测试用例
loop 执行过程
TestExecution->>TestExecution : 更新状态
TestExecution->>Screenshot : 保存截图
TestExecution->>TestExecution : 记录日志
end
TestExecution->>TestExecution : 计算通过率
TestExecution->>User : 返回执行结果
```

**图表来源**
- [apps/ui_automation/models.py:463-531](file://apps/ui_automation/models.py#L463-L531)
- [apps/ui_automation/models.py:653-699](file://apps/ui_automation/models.py#L653-L699)

执行模型的关键特性：
- **多执行源支持**: 支持手动执行、套件执行、定时任务执行
- **状态跟踪**: 完整的状态跟踪机制，包括待执行、运行中、成功、失败、中止
- **结果统计**: 自动计算通过数、失败数、跳过数和通过率
- **日志管理**: 详细的执行日志记录和错误信息存储

**章节来源**
- [apps/ui_automation/models.py:463-531](file://apps/ui_automation/models.py#L463-L531)
- [apps/ui_automation/models.py:653-699](file://apps/ui_automation/models.py#L653-L699)

### AI智能模式模型分析

AI 智能模式提供了智能化的测试生成和执行能力：

```mermaid
classDiagram
class AICase {
+BigInteger id
+ForeignKey project
+String name
+TextField description
+TextField task_description
+DateTime created_at
+DateTime updated_at
+ForeignKey created_by
}
class AIExecutionRecord {
+BigInteger id
+ForeignKey project
+ForeignKey ai_case
+String case_name
+TextField task_description
+String execution_mode
+String status
+DateTime start_time
+DateTime end_time
+Float duration
+TextField logs
+JSON steps_completed
+JSON planned_tasks
+ForeignKey executed_by
+String gif_path
+JSON screenshots_sequence
}
class BrowserAgent {
+String execution_mode
+Boolean enable_gif
+String case_name
+run_task()
+analyze_task()
+run_full_process()
}
AICase --> AIExecutionRecord : "生成"
BrowserAgent --> AIExecutionRecord : "创建"
```

**图表来源**
- [apps/ui_automation/models.py:1005-1059](file://apps/ui_automation/models.py#L1005-L1059)
- [apps/ui_automation/ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)

AI 模型的独特设计：
- **任务规划**: 支持任务规划和步骤跟踪
- **GIF录制**: 支持测试过程的 GIF 录制功能
- **智能分析**: 集成浏览器代理，支持智能任务分析和执行
- **状态管理**: 完整的任务状态管理，包括等待中、执行中、成功、失败、已停止

**章节来源**
- [apps/ui_automation/models.py:1005-1059](file://apps/ui_automation/models.py#L1005-L1059)
- [apps/ui_automation/ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)

## 依赖关系分析

UI 自动化平台的数据模型依赖关系清晰，遵循 Django 的最佳实践：

```mermaid
graph TD
subgraph "核心依赖"
A[django.contrib.auth.models.User<br/>用户模型]
B[apps.core.models.UnifiedNotificationConfig<br/>统一通知配置]
end
subgraph "UI自动化模型"
C[UiProject]
D[Element]
E[TestScript]
F[TestSuite]
G[TestExecution]
H[AICase]
I[AIExecutionRecord]
end
subgraph "辅助模型"
J[LocatorStrategy]
K[ElementGroup]
L[PageObject]
M[PageObjectElement]
N[TestCase]
O[Screenshot]
end
A --> C
A --> D
A --> E
A --> F
A --> G
A --> H
A --> I
A --> N
B --> C
B --> F
B --> G
C --> D
C --> E
C --> F
C --> H
D --> J
D --> K
E --> F
F --> G
G --> O
H --> I
```

**图表来源**
- [apps/ui_automation/models.py:1-1059](file://apps/ui_automation/models.py#L1-L1059)
- [apps/core/models.py:10-64](file://apps/core/models.py#L10-L64)

**章节来源**
- [apps/ui_automation/models.py:1-1059](file://apps/ui_automation/models.py#L1-L1059)
- [apps/core/models.py:10-64](file://apps/core/models.py#L10-L64)

## 性能考虑

UI 自动化平台在设计时充分考虑了性能优化：

### 索引优化
- **元素查询索引**: 在 `project` 和 `page` 字段上建立复合索引，优化元素查询性能
- **状态查询索引**: 在 `validation_status` 字段上建立索引，加速元素状态查询
- **操作记录索引**: 在 `-created_at`、`resource_type`、`user` 字段上建立复合索引，优化操作日志查询

### 查询优化
- **选择性预加载**: 使用 `select_related` 和 `prefetch_related` 减少数据库查询次数
- **批量操作**: 提供批量更新和批量删除操作，减少数据库往返
- **缓存策略**: 对常用配置和静态数据进行缓存

### 并发控制
- **原子操作**: 使用 `F()` 表达式进行原子计数更新
- **事务管理**: 关键操作使用数据库事务确保数据一致性
- **锁机制**: 对重要资源使用数据库锁防止并发冲突

### 存储优化
- **JSON 字段**: 合理使用 JSON 字段存储动态配置和日志数据
- **文件存储**: 截图和 GIF 文件使用独立的存储策略
- **压缩存储**: 对大文本内容进行压缩存储

## 故障排除指南

### 常见问题及解决方案

**1. 元素定位失败**
- 检查 `backup_locators` 配置是否正确
- 验证 `locator_strategy` 是否匹配当前页面
- 查看 `validation_status` 和 `validation_message` 字段

**2. 页面对象生成失败**
- 确认 `PageObjectElement` 关联是否正确
- 检查 `method_name` 是否唯一
- 验证 `is_property` 设置是否符合预期

**3. 执行记录异常**
- 检查 `TestExecution` 的状态转换逻辑
- 验证 `result_data` 和 `error_message` 字段
- 查看 `screenshots` 序列是否完整

**4. AI 执行失败**
- 检查 `AIExecutionRecord` 的状态字段
- 验证 `planned_tasks` 和 `steps_completed` 的一致性
- 查看 `logs` 字段中的错误信息

**章节来源**
- [apps/ui_automation/models.py:701-744](file://apps/ui_automation/models.py#L701-L744)

## 结论

UI 自动化平台的数据模型设计体现了以下特点：

1. **完整性**: 覆盖了 UI 自动化测试的完整生命周期
2. **灵活性**: 支持多种元素类型、定位策略和执行模式
3. **扩展性**: 模块化设计便于功能扩展和维护
4. **性能**: 通过索引优化和查询优化提升系统性能
5. **可靠性**: 完善的错误处理和状态管理机制

该数据模型为 UI 自动化测试提供了坚实的基础，支持从元素管理到智能执行的完整自动化测试流程。通过合理的表结构设计和关系建模，确保了系统的可维护性和可扩展性。