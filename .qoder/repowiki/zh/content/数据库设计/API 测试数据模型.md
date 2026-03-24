# API 测试数据模型

<cite>
**本文档引用的文件**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/migrations/0001_initial.py](file://apps/api_testing/migrations/0001_initial.py)
- [apps/api_testing/migrations/0002_initial.py](file://apps/api_testing/migrations/0002_initial.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/api_testing/operation_logger.py](file://apps/api_testing/operation_logger.py)
- [apps/api_testing/variable_resolver.py](file://apps/api_testing/variable_resolver.py)
- [apps/api_testing/admin.py](file://apps/api_testing/admin.py)
- [apps/api_testing/urls.py](file://apps/api_testing/urls.py)
- [apps/testsuites/models.py](file://apps/testsuites/models.py)
- [apps/testcases/models.py](file://apps/testcases/models.py)
- [apps/projects/models.py](file://apps/projects/models.py)
- [apps/users/models.py](file://apps/users/models.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介

本文档详细阐述了 API 测试平台的核心数据模型设计，涵盖接口管理、环境配置、请求历史、断言规则、测试套件与测试用例的关系、定时任务模型以及数据验证规则。通过对 Django ORM 模型、迁移脚本、序列化器和视图层的深入分析，为开发者提供完整的数据库设计方案和最佳实践指导。

## 项目结构

API 测试模块位于 `apps/api_testing/` 目录下，采用标准的 Django 应用结构：

```mermaid
graph TB
subgraph "API 测试应用结构"
Models[models.py<br/>核心数据模型]
Migrations[migrations/<br/>数据库迁移]
Serializers[serializers.py<br/>数据序列化]
Views[views.py<br/>业务逻辑处理]
Utils[utils.py<br/>工具函数]
Admin[admin.py<br/>后台管理]
URLs[urls.py<br/>路由配置]
OperationLogger[operation_logger.py<br/>操作日志]
VariableResolver[variable_resolver.py<br/>变量解析]
end
Models --> Serializers
Serializers --> Views
Views --> Utils
Views --> OperationLogger
Views --> VariableResolver
Models --> Migrations
Views --> URLs
Admin --> Models
```

**图表来源**
- [apps/api_testing/models.py:1-639](file://apps/api_testing/models.py#L1-L639)
- [apps/api_testing/serializers.py:1-827](file://apps/api_testing/serializers.py#L1-L827)
- [apps/api_testing/views.py:1-2792](file://apps/api_testing/views.py#L1-L2792)

**章节来源**
- [apps/api_testing/models.py:1-639](file://apps/api_testing/models.py#L1-L639)
- [apps/api_testing/migrations/0001_initial.py:1-309](file://apps/api_testing/migrations/0001_initial.py#L1-L309)
- [apps/api_testing/migrations/0002_initial.py:1-205](file://apps/api_testing/migrations/0002_initial.py#L1-L205)

## 核心组件

### API 项目模型 (ApiProject)

API 项目模型是整个测试体系的基础，支持 HTTP 和 WebSocket 两种项目类型，包含项目状态管理和团队协作功能。

```mermaid
classDiagram
class ApiProject {
+CharField name
+TextField description
+CharField project_type
+CharField status
+DateField start_date
+DateField end_date
+ForeignKey owner
+ManyToManyField members
+DateTimeField created_at
+DateTimeField updated_at
}
class User {
+CharField username
+CharField email
}
ApiProject --> User : "拥有者"
ApiProject --> User : "成员"
```

**图表来源**
- [apps/api_testing/models.py:9-40](file://apps/api_testing/models.py#L9-L40)

### API 集合模型 (ApiCollection)

API 集合提供层次化的接口组织结构，支持嵌套父子关系和排序功能。

```mermaid
classDiagram
class ApiCollection {
+CharField name
+TextField description
+IntegerField order
+ForeignKey project
+ForeignKey parent
+DateTimeField created_at
+DateTimeField updated_at
}
ApiCollection --> ApiProject : "属于"
ApiCollection --> ApiCollection : "父子关系"
```

**图表来源**
- [apps/api_testing/models.py:43-62](file://apps/api_testing/models.py#L43-L62)

### API 请求模型 (ApiRequest)

API 请求模型是核心的数据承载单元，支持多种请求类型、方法和复杂的配置选项。

```mermaid
classDiagram
class ApiRequest {
+CharField name
+TextField description
+CharField request_type
+CharField method
+TextField url
+JSONField headers
+JSONField params
+JSONField body
+JSONField auth
+TextField pre_request_script
+TextField post_request_script
+JSONField assertions
+IntegerField order
+ForeignKey collection
+ForeignKey created_by
+DateTimeField created_at
+DateTimeField updated_at
}
class ApiCollection {
+CharField name
}
class User {
+CharField username
}
ApiRequest --> ApiCollection : "属于"
ApiRequest --> User : "创建者"
```

**图表来源**
- [apps/api_testing/models.py:65-109](file://apps/api_testing/models.py#L65-L109)

### 环境变量模型 (Environment)

环境变量模型提供灵活的环境配置管理，支持全局和局部环境变量。

```mermaid
classDiagram
class Environment {
+CharField name
+CharField scope
+JSONField variables
+BooleanField is_active
+ForeignKey project
+ForeignKey created_by
+DateTimeField created_at
+DateTimeField updated_at
}
class ApiProject {
+CharField name
}
class User {
+CharField username
}
Environment --> ApiProject : "关联项目"
Environment --> User : "创建者"
```

**图表来源**
- [apps/api_testing/models.py:112-135](file://apps/api_testing/models.py#L112-L135)

### 请求历史模型 (RequestHistory)

请求历史模型记录每次 API 请求的详细信息和执行结果。

```mermaid
classDiagram
class RequestHistory {
+ForeignKey request
+ForeignKey environment
+JSONField request_data
+JSONField response_data
+IntegerField status_code
+FloatField response_time
+TextField error_message
+JSONField assertions_results
+ForeignKey executed_by
+DateTimeField executed_at
}
class ApiRequest {
+CharField name
}
class Environment {
+CharField name
}
class User {
+CharField username
}
RequestHistory --> ApiRequest : "关联请求"
RequestHistory --> Environment : "使用环境"
RequestHistory --> User : "执行者"
```

**图表来源**
- [apps/api_testing/models.py:138-159](file://apps/api_testing/models.py#L138-L159)

### 测试套件模型 (TestSuite)

测试套件模型管理多个 API 请求的组合执行，支持复杂的测试场景编排。

```mermaid
classDiagram
class TestSuite {
+ForeignKey project
+CharField name
+TextField description
+ManyToManyField requests
+ForeignKey environment
+ForeignKey created_by
+DateTimeField created_at
+DateTimeField updated_at
}
class ApiProject {
+CharField name
}
class ApiRequest {
+CharField name
}
class Environment {
+CharField name
}
class User {
+CharField username
}
TestSuite --> ApiProject : "属于项目"
TestSuite --> ApiRequest : "包含请求"
TestSuite --> Environment : "执行环境"
TestSuite --> User : "创建者"
```

**图表来源**
- [apps/api_testing/models.py:162-183](file://apps/api_testing/models.py#L162-L183)

### 测试套件请求关联模型 (TestSuiteRequest)

测试套件请求关联模型实现测试套件与 API 请求之间的多对多关系，并支持执行顺序和断言配置。

```mermaid
classDiagram
class TestSuiteRequest {
+ForeignKey test_suite
+ForeignKey request
+IntegerField order
+JSONField assertions
+BooleanField enabled
}
class TestSuite {
+CharField name
}
class ApiRequest {
+CharField name
}
TestSuiteRequest --> TestSuite : "属于套件"
TestSuiteRequest --> ApiRequest : "关联请求"
```

**图表来源**
- [apps/api_testing/models.py:186-202](file://apps/api_testing/models.py#L186-L202)

### 定时任务模型 (ScheduledTask)

定时任务模型提供强大的调度功能，支持 Cron 表达式、固定间隔和单次执行等多种触发方式。

```mermaid
classDiagram
class ScheduledTask {
+CharField name
+TextField description
+CharField task_type
+CharField trigger_type
+CharField cron_expression
+IntegerField interval_seconds
+DateTimeField execute_at
+ForeignKey test_suite
+ForeignKey api_request
+ForeignKey environment
+CharField status
+DateTimeField last_run_time
+DateTimeField next_run_time
+IntegerField total_runs
+IntegerField successful_runs
+IntegerField failed_runs
+JSONField last_result
+TextField error_message
+BooleanField notify_on_success
+BooleanField notify_on_failure
+JSONField notify_emails
+ForeignKey created_by
+DateTimeField created_at
+DateTimeField updated_at
}
class TestSuite {
+CharField name
}
class ApiRequest {
+CharField name
}
class Environment {
+CharField name
}
class User {
+CharField username
}
ScheduledTask --> TestSuite : "执行套件"
ScheduledTask --> ApiRequest : "执行请求"
ScheduledTask --> Environment : "执行环境"
ScheduledTask --> User : "创建者"
```

**图表来源**
- [apps/api_testing/models.py:239-309](file://apps/api_testing/models.py#L239-L309)

### 任务执行日志模型 (TaskExecutionLog)

任务执行日志模型记录定时任务的执行过程和结果。

```mermaid
classDiagram
class TaskExecutionLog {
+ForeignKey task
+CharField status
+DateTimeField start_time
+DateTimeField end_time
+FloatField duration
+JSONField result
+TextField error_message
+ForeignKey executed_by
+DateTimeField created_at
}
class ScheduledTask {
+CharField name
}
class User {
+CharField username
}
TaskExecutionLog --> ScheduledTask : "关联任务"
TaskExecutionLog --> User : "执行者"
```

**图表来源**
- [apps/api_testing/models.py:355-383](file://apps/api_testing/models.py#L355-L383)

**章节来源**
- [apps/api_testing/models.py:1-639](file://apps/api_testing/models.py#L1-L639)

## 架构概览

API 测试系统的整体架构采用分层设计，各组件之间通过清晰的边界进行交互：

```mermaid
graph TB
subgraph "表现层"
Frontend[前端界面]
API[RESTful API]
end
subgraph "业务逻辑层"
Views[视图层]
Serializers[序列化器]
Utils[工具函数]
OperationLogger[操作日志]
end
subgraph "数据访问层"
Models[Django Models]
Migrations[数据库迁移]
end
subgraph "数据存储层"
PostgreSQL[PostgreSQL 数据库]
Redis[Redis 缓存]
end
Frontend --> API
API --> Views
Views --> Serializers
Views --> Utils
Views --> OperationLogger
Serializers --> Models
Views --> Models
Models --> Migrations
Models --> PostgreSQL
Utils --> Redis
```

**图表来源**
- [apps/api_testing/views.py:1-2792](file://apps/api_testing/views.py#L1-L2792)
- [apps/api_testing/serializers.py:1-827](file://apps/api_testing/serializers.py#L1-L827)
- [apps/api_testing/models.py:1-639](file://apps/api_testing/models.py#L1-L639)

## 详细组件分析

### 数据验证规则和业务逻辑

API 测试模型实现了多层次的数据验证和业务逻辑控制：

#### 字段约束验证

```mermaid
flowchart TD
Start[数据提交] --> ValidateFields[字段验证]
ValidateFields --> CheckRequired{必填字段检查}
CheckRequired --> |缺失| ReturnError[返回验证错误]
CheckRequired --> |完整| CheckTypes[数据类型验证]
CheckTypes --> CheckRanges{范围验证}
CheckRanges --> |超出范围| ReturnRangeError[返回范围错误]
CheckRanges --> |符合要求| CheckUnique{唯一性验证}
CheckUnique --> |重复| ReturnUniqueError[返回唯一性错误]
CheckUnique --> |唯一| BusinessLogic[业务逻辑验证]
BusinessLogic --> Pass[验证通过]
ReturnError --> End[结束]
ReturnRangeError --> End
ReturnUniqueError --> End
Pass --> End
```

**图表来源**
- [apps/api_testing/serializers.py:47-53](file://apps/api_testing/serializers.py#L47-L53)
- [apps/api_testing/serializers.py:142-147](file://apps/api_testing/serializers.py#L142-L147)

#### 断言规则实现

断言系统支持多种断言类型，每种类型都有特定的验证逻辑：

```mermaid
classDiagram
class AssertionSystem {
+execute_assertions(response, assertions) List
+status_code_assertion() Boolean
+response_time_assertion() Boolean
+contains_assertion() Boolean
+json_path_assertion() Boolean
+header_assertion() Boolean
+equals_assertion() Boolean
}
class AssertionResult {
+String name
+String type
+Boolean passed
+Any expected
+Any actual
+String error
}
AssertionSystem --> AssertionResult : "生成"
```

**图表来源**
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)

#### 触发器类型验证

定时任务的触发器类型验证确保任务配置的有效性：

**章节来源**
- [apps/api_testing/serializers.py:266-294](file://apps/api_testing/serializers.py#L266-L294)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)

### 测试套件与测试用例的关系

API 测试系统同时支持两种测试套件模型：API 测试套件和通用测试套件。

```mermaid
erDiagram
TEST_SUITE {
int id PK
string name
text description
int project_id FK
int environment_id FK
int created_by FK
datetime created_at
datetime updated_at
}
API_TEST_SUITE_REQUEST {
int id PK
int test_suite_id FK
int request_id FK
int order
json assertions
boolean enabled
}
API_REQUEST {
int id PK
string name
text description
string request_type
string method
text url
json headers
json params
json body
json assertions
int collection_id FK
int created_by FK
datetime created_at
datetime updated_at
}
TEST_CASE {
int id PK
string title
text description
string priority
string status
string test_type
int project_id FK
int author_id FK
datetime created_at
datetime updated_at
}
TEST_SUITE_CASE {
int id PK
int testsuite_id FK
int testcase_id FK
int order
}
TEST_SUITE ||--o{ API_TEST_SUITE_REQUEST : "包含"
API_TEST_SUITE_REQUEST }o--|| API_REQUEST : "关联"
TEST_SUITE ||--o{ TEST_SUITE_CASE : "包含"
TEST_SUITE_CASE }o--|| TEST_CASE : "关联"
```

**图表来源**
- [apps/api_testing/models.py:162-202](file://apps/api_testing/models.py#L162-L202)
- [apps/testsuites/models.py:7-34](file://apps/testsuites/models.py#L7-L34)
- [apps/testcases/models.py:7-48](file://apps/testcases/models.py#L7-L48)

**章节来源**
- [apps/api_testing/models.py:162-202](file://apps/api_testing/models.py#L162-L202)
- [apps/testsuites/models.py:7-34](file://apps/testsuites/models.py#L7-L34)
- [apps/testcases/models.py:7-48](file://apps/testcases/models.py#L7-L48)

### 定时任务模型详细分析

定时任务模型提供了完整的调度功能，包括 Cron 表达式解析、执行状态跟踪和通知机制。

```mermaid
sequenceDiagram
participant Scheduler as "调度器"
participant Task as "定时任务"
participant Cron as "Cron解析器"
participant Executor as "执行器"
participant Logger as "日志记录"
Scheduler->>Task : 检查任务状态
Task->>Task : should_run_now()
alt 任务需要执行
Task->>Cron : calculate_next_run()
Cron-->>Task : 下次运行时间
Task->>Executor : 执行任务
Executor->>Logger : 记录执行日志
Logger-->>Executor : 执行结果
Executor-->>Task : 任务完成
Task->>Task : update_run_stats()
else 任务不需要执行
Task-->>Scheduler : 等待下次检查
end
```

**图表来源**
- [apps/api_testing/models.py:311-352](file://apps/api_testing/models.py#L311-L352)

**章节来源**
- [apps/api_testing/models.py:239-352](file://apps/api_testing/models.py#L239-L352)

## 依赖分析

API 测试模块与其他应用模块的依赖关系如下：

```mermaid
graph TB
subgraph "核心应用"
Users[users.models.User]
Projects[projects.models.Project]
end
subgraph "API 测试应用"
ApiProject[ApiProject]
ApiCollection[ApiCollection]
ApiRequest[ApiRequest]
Environment[Environment]
RequestHistory[RequestHistory]
TestSuite[TestSuite]
TestSuiteRequest[TestSuiteRequest]
ScheduledTask[ScheduledTask]
TaskExecutionLog[TaskExecutionLog]
NotificationLog[NotificationLog]
TaskNotificationSetting[TaskNotificationSetting]
OperationLog[OperationLog]
AIServiceConfig[AIServiceConfig]
end
subgraph "其他应用"
TestSuites[testsuites.models.TestSuite]
TestCases[testcases.models.TestCase]
end
Users --> ApiProject
Users --> ApiCollection
Users --> ApiRequest
Users --> Environment
Users --> RequestHistory
Users --> TestSuite
Users --> TestSuiteRequest
Users --> ScheduledTask
Users --> TaskExecutionLog
Users --> NotificationLog
Users --> TaskNotificationSetting
Users --> OperationLog
Users --> AIServiceConfig
Projects --> ApiProject
Projects --> ApiCollection
Projects --> TestSuite
TestSuites --> TestSuite
TestCases --> TestSuiteRequest
```

**图表来源**
- [apps/api_testing/models.py:1-639](file://apps/api_testing/models.py#L1-L639)
- [apps/users/models.py:5-13](file://apps/users/models.py#L5-L13)
- [apps/projects/models.py:5-29](file://apps/projects/models.py#L5-L29)
- [apps/testsuites/models.py:7-15](file://apps/testsuites/models.py#L7-L15)
- [apps/testcases/models.py:7-32](file://apps/testcases/models.py#L7-L32)

**章节来源**
- [apps/api_testing/models.py:1-639](file://apps/api_testing/models.py#L1-L639)
- [apps/users/models.py:1-31](file://apps/users/models.py#L1-L31)
- [apps/projects/models.py:1-65](file://apps/projects/models.py#L1-L65)

## 性能考虑

### 查询优化策略

1. **索引设计优化**
   - 操作日志表建立了复合索引以支持高频查询
   - 通知日志表针对状态、类型和时间字段建立专门索引
   - AI 服务配置表针对服务类型和激活状态建立索引

2. **查询优化技巧**
   - 使用 select_related() 和 prefetch_related() 减少 N+1 查询
   - 对于大数据量的表，采用分页查询和限制返回字段
   - 利用数据库原生函数进行复杂查询

3. **缓存策略**
   - 对频繁访问的配置信息使用 Redis 缓存
   - 结果集缓存适用于稳定的报表数据

### 索引设计建议

```sql
-- 操作日志表索引
CREATE INDEX api_operation_logs_created_at_idx ON api_operation_logs(created_at DESC);
CREATE INDEX api_operation_logs_resource_idx ON api_operation_logs(resource_type, resource_id);
CREATE INDEX api_operation_logs_user_created_idx ON api_operation_logs(user_id, created_at DESC);

-- 通知日志表索引  
CREATE INDEX api_notification_logs_status_idx ON api_notification_logs(status);
CREATE INDEX api_notification_logs_type_idx ON api_notification_logs(notification_type);
CREATE INDEX api_notification_logs_created_idx ON api_notification_logs(created_at DESC);

-- AI 服务配置表索引
CREATE INDEX api_ai_service_configs_type_role_idx ON api_ai_service_configs(service_type, role);
CREATE INDEX api_ai_service_configs_active_idx ON api_ai_service_configs(is_active);
```

### 性能调优方案

1. **数据库层面优化**
   - 定期分析和更新表统计信息
   - 监控慢查询日志，识别性能瓶颈
   - 合理使用数据库连接池

2. **应用层面优化**
   - 实现异步任务处理高耗时操作
   - 使用数据库事务减少锁竞争
   - 实施合理的数据分片策略

## 故障排除指南

### 常见问题诊断

1. **定时任务不执行**
   - 检查任务状态是否为 ACTIVE
   - 验证下次运行时间是否正确计算
   - 确认 Cron 表达式格式是否正确

2. **断言失败**
   - 检查断言配置是否正确
   - 验证响应数据格式和内容
   - 确认 JSONPath 表达式有效性

3. **环境变量解析错误**
   - 验证变量名格式是否正确
   - 检查变量值的数据类型
   - 确认变量作用域设置

### 错误处理机制

```mermaid
flowchart TD
Request[请求处理] --> TryExecute[Try Execute]
TryExecute --> Success{执行成功?}
Success --> |是| LogSuccess[记录成功日志]
Success --> |否| CatchError[Catch Exception]
CatchError --> LogError[记录错误日志]
LogError --> SaveHistory[保存错误历史]
SaveHistory --> ReturnError[返回错误响应]
LogSuccess --> ReturnSuccess[返回成功响应]
```

**图表来源**
- [apps/api_testing/views.py:499-515](file://apps/api_testing/views.py#L499-L515)

**章节来源**
- [apps/api_testing/views.py:499-515](file://apps/api_testing/views.py#L499-L515)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)

## 结论

API 测试数据模型设计充分考虑了现代测试需求的复杂性和多样性。通过清晰的实体关系设计、完善的验证机制、灵活的调度功能和高效的性能优化策略，为 API 测试平台提供了坚实的数据基础。

该设计的主要优势包括：
- **模块化设计**：各组件职责明确，便于维护和扩展
- **强类型约束**：通过 Django 模型提供完整的数据验证
- **灵活的调度**：支持多种触发方式满足不同场景需求
- **完善的审计**：详细的操作日志和执行记录
- **高性能优化**：合理的索引设计和查询优化策略

未来可以在以下方面进一步改进：
- 实施更细粒度的权限控制
- 增加数据备份和恢复机制
- 优化大规模数据的处理能力
- 增强监控和告警功能

## 附录

### 数据库迁移脚本示例

以下是关键表的迁移脚本结构：

```python
# API 项目表迁移
migrations.CreateModel(
    name='ApiProject',
    fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('name', models.CharField(max_length=200, verbose_name='项目名称')),
        ('description', models.TextField(blank=True, verbose_name='项目描述')),
        ('project_type', models.CharField(choices=[('HTTP', 'HTTP'), ('WEBSOCKET', 'WebSocket')], max_length=20, verbose_name='项目类型')),
        ('status', models.CharField(choices=[('NOT_STARTED', '未开始'), ('IN_PROGRESS', '进行中'), ('COMPLETED', '已结束')], max_length=20, verbose_name='项目状态')),
        # ... 其他字段
    ],
    options={
        'verbose_name': 'API项目',
        'verbose_name_plural': 'API项目',
        'db_table': 'api_projects',
        'ordering': ['-created_at'],
    },
)

# 测试套件请求关联表迁移
migrations.CreateModel(
    name='TestSuiteRequest',
    fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('order', models.IntegerField(default=0, verbose_name='执行顺序')),
        ('assertions', models.JSONField(default=list, verbose_name='断言规则')),
        ('enabled', models.BooleanField(default=True, verbose_name='是否启用')),
        ('request', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='api_testing.apirequest', verbose_name='API请求')),
        ('test_suite', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='api_testing.testsuite', verbose_name='测试套件')),
    ],
    options={
        'verbose_name': '套件请求',
        'verbose_name_plural': '套件请求',
        'db_table': 'api_test_suite_requests',
        'ordering': ['order'],
    },
)
```

**章节来源**
- [apps/api_testing/migrations/0001_initial.py:15-309](file://apps/api_testing/migrations/0001_initial.py#L15-L309)
- [apps/api_testing/migrations/0002_initial.py:18-171](file://apps/api_testing/migrations/0002_initial.py#L18-L171)

### API 接口设计

```mermaid
graph LR
subgraph "API 端点"
Projects[GET/POST/PUT/DELETE /api-testing/projects/]
Collections[GET/POST/PUT/DELETE /api-testing/collections/]
Requests[GET/POST/PUT/DELETE /api-testing/requests/]
Environments[GET/POST/PUT/DELETE /api-testing/environments/]
Histories[GET/POST/DELETE /api-testing/histories/]
TestSuites[GET/POST/PUT/DELETE /api-testing/test-suites/]
ScheduledTasks[GET/POST/PUT/DELETE /api-testing/scheduled-tasks/]
end
subgraph "动作"
Execute[POST /api-testing/requests/{id}/execute/]
ExecuteSuite[POST /api-testing/test-suites/{id}/execute/]
ActivateEnv[POST /api-testing/environments/{id}/activate/]
BatchDelete[POST /api-testing/histories/batch-delete/]
end
Requests --> Execute
TestSuites --> ExecuteSuite
Environments --> ActivateEnv
Histories --> BatchDelete
```

**图表来源**
- [apps/api_testing/urls.py:14-31](file://apps/api_testing/urls.py#L14-L31)
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)