# APP 自动化数据模型

<cite>
**本文档引用的文件**
- [models.py](file://apps/app_automation/models.py)
- [constants.py](file://apps/app_automation/constants.py)
- [device_manager.py](file://apps/app_automation/managers/device_manager.py)
- [ui_flow_runner.py](file://apps/app_automation/runners/ui_flow_runner.py)
- [airtest_base.py](file://apps/app_automation/utils/airtest_base.py)
- [device_views.py](file://apps/app_automation/views/device_views.py)
- [execution_views.py](file://apps/app_automation/views/execution_views.py)
- [component_views.py](file://apps/app_automation/views/component_views.py)
- [tasks.py](file://apps/app_automation/tasks.py)
- [test_executor.py](file://apps/app_automation/executors/test_executor.py)
- [serializers.py](file://apps/app_automation/serializers.py)
- [test_app_flow.py](file://apps/app_automation/tests/test_app_flow.py)
- [image_helpers.py](file://apps/app_automation/utils/image_helpers.py)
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

## 简介

本文件为 APP 自动化测试平台的核心数据模型设计文档，全面阐述了设备管理、Airtest 脚本、UI Flow 编排、组件库等模块的数据库设计。重点解释设备信息与测试执行之间的关联关系，包括设备状态跟踪、资源分配、并发控制等关键技术实现；详细说明 Airtest 脚本模型的设计，包括脚本结构、参数传递、执行上下文等数据存储方案；提供组件库模型的设计说明，包括组件定义、版本管理、依赖关系等复杂关系的数据库实现；并涵盖移动端特有的数据模型设计考虑，如截图存储、日志管理、性能指标等。

## 项目结构

APP 自动化模块位于 `apps/app_automation/` 目录下，采用按功能分层的组织方式：

```mermaid
graph TB
subgraph "应用层"
V1[视图层<br/>device_views.py, execution_views.py, component_views.py]
S1[序列化器<br/>serializers.py]
end
subgraph "业务逻辑层"
M1[模型层<br/>models.py]
C1[常量定义<br/>constants.py]
T1[任务调度<br/>tasks.py]
end
subgraph "执行引擎层"
R1[UI Flow 执行器<br/>ui_flow_runner.py]
E1[测试执行器<br/>test_executor.py]
D1[设备管理器<br/>device_manager.py]
A1[Airtest 基础类<br/>airtest_base.py]
end
subgraph "工具层"
U1[图片工具<br/>image_helpers.py]
T2[测试用例<br/>test_app_flow.py]
end
V1 --> S1
S1 --> M1
T1 --> M1
R1 --> M1
E1 --> M1
D1 --> M1
A1 --> M1
V1 --> T1
V1 --> R1
V1 --> E1
V1 --> D1
V1 --> A1
```

**图表来源**
- [models.py:1-835](file://apps/app_automation/models.py#L1-L835)
- [device_views.py:1-286](file://apps/app_automation/views/device_views.py#L1-L286)
- [ui_flow_runner.py:1-800](file://apps/app_automation/runners/ui_flow_runner.py#L1-L800)

**章节来源**
- [models.py:1-835](file://apps/app_automation/models.py#L1-L835)
- [device_views.py:1-286](file://apps/app_automation/views/device_views.py#L1-L286)

## 核心组件

### 设备管理模型

设备管理是 APP 自动化的核心基础设施，负责设备的发现、连接、状态管理和资源分配。

#### 设备状态管理

设备状态采用严格的枚举控制，确保状态转换的正确性：

```mermaid
stateDiagram-v2
[*] --> 离线
离线 --> 可用 : 设备发现
可用 --> 在线 : 设备连接
在线 --> 锁定 : 设备锁定
锁定 --> 可用 : 设备释放
锁定 --> 过期释放 : 锁定超时
在线 --> 离线 : 设备断开
可用 --> 离线 : 设备断开
```

**图表来源**
- [constants.py:7-13](file://apps/app_automation/constants.py#L7-L13)
- [models.py:65-141](file://apps/app_automation/models.py#L65-L141)

#### 设备连接类型

支持多种设备连接方式：
- 本地模拟器 (`emulator`)
- 远程模拟器 (`remote_emulator`)  
- 真实设备 (`real_device`)

#### 设备规格管理

设备规格通过 JSON 字段存储，支持 RAM、CPU、分辨率等硬件信息的灵活扩展。

**章节来源**
- [models.py:65-141](file://apps/app_automation/models.py#L65-L141)
- [constants.py:7-13](file://apps/app_automation/constants.py#L7-L13)

### UI 元素管理模型

UI 元素管理统一了图片、坐标、区域三种元素类型的存储和查询：

```mermaid
classDiagram
class AppElement {
+String 名称
+String 类型
+JSON 标签
+JSON 配置
+JSON 分辨率配置
+Integer 使用次数
+DateTime 最后使用时间
+Boolean 启用状态
+increment_usage() void
}
class 元素类型 {
<<enumeration>>
IMAGE : 图片元素
POS : 坐标元素
REGION : 区域元素
}
AppElement --> 元素类型 : 使用
```

**图表来源**
- [models.py:143-262](file://apps/app_automation/models.py#L143-L262)

**章节来源**
- [models.py:143-262](file://apps/app_automation/models.py#L143-L262)

### 组件库模型

组件库采用两级结构设计，支持基础组件和自定义组件的组合：

```mermaid
classDiagram
class AppComponent {
+String 组件名称
+String 组件类型
+String 类别
+String 描述
+JSON Schema
+JSON 默认配置
+Boolean 启用状态
+Integer 排序
}
class AppCustomComponent {
+String 组件名称
+String 组件类型
+String 描述
+JSON 参数Schema
+JSON 默认参数
+JSON 组合步骤
+Boolean 启用状态
+Integer 排序
}
class AppComponentPackage {
+String 包名称
+String 版本
+String 描述
+String 作者
+String 来源
+JSON 包清单
}
AppCustomComponent --> AppComponent : 组合
AppComponentPackage --> AppComponent : 导入
```

**图表来源**
- [models.py:264-343](file://apps/app_automation/models.py#L264-L343)

**章节来源**
- [models.py:264-343](file://apps/app_automation/models.py#L264-L343)

### 测试执行模型

测试执行模型贯穿整个测试生命周期，从任务调度到结果统计：

```mermaid
classDiagram
class AppTestExecution {
+String 执行状态
+String 测试结果
+String 任务ID
+Integer 进度
+DateTime 开始时间
+DateTime 结束时间
+Float 执行时长
+String 报告路径
+String 错误信息
+Integer 总步骤数
+Integer 通过步骤数
+Integer 失败步骤数
}
class AppScheduledTask {
+String 任务类型
+String 触发器类型
+String 任务状态
+String 通知类型
+JSON Cron表达式
+Integer 间隔秒数
+DateTime 执行时间
+Integer 总运行次数
+Integer 成功次数
+Integer 失败次数
+JSON 最后执行结果
}
AppTestExecution --> AppTestExecution : 关联
AppScheduledTask --> AppTestExecution : 触发
```

**图表来源**
- [models.py:539-746](file://apps/app_automation/models.py#L539-L746)

**章节来源**
- [models.py:539-746](file://apps/app_automation/models.py#L539-L746)

## 架构概览

APP 自动化平台采用分层架构设计，各层职责清晰，耦合度低：

```mermaid
graph TB
subgraph "表现层"
UI[前端界面]
API[RESTful API]
end
subgraph "控制层"
DeviceViews[设备视图]
ExecutionViews[执行视图]
ComponentViews[组件视图]
end
subgraph "服务层"
DeviceManager[设备管理器]
UiFlowRunner[UI Flow执行器]
TestExecutor[测试执行器]
TaskScheduler[任务调度器]
end
subgraph "持久层"
DeviceModel[设备模型]
ElementModel[元素模型]
ComponentModel[组件模型]
ExecutionModel[执行模型]
end
UI --> API
API --> DeviceViews
API --> ExecutionViews
API --> ComponentViews
DeviceViews --> DeviceManager
ExecutionViews --> TestExecutor
ComponentViews --> UiFlowRunner
DeviceManager --> DeviceModel
TestExecutor --> ExecutionModel
UiFlowRunner --> ElementModel
UiFlowRunner --> ComponentModel
TaskScheduler --> ExecutionModel
TaskScheduler --> DeviceModel
```

**图表来源**
- [device_views.py:34-286](file://apps/app_automation/views/device_views.py#L34-L286)
- [execution_views.py:24-165](file://apps/app_automation/views/execution_views.py#L24-L165)
- [component_views.py:25-306](file://apps/app_automation/views/component_views.py#L25-L306)

## 详细组件分析

### 设备管理系统

#### 设备发现与连接流程

```mermaid
sequenceDiagram
participant Client as 客户端
participant DeviceViews as 设备视图
participant DeviceManager as 设备管理器
participant ADB as ADB工具
participant DB as 数据库
Client->>DeviceViews : GET /devices/discover
DeviceViews->>DeviceManager : list_devices()
DeviceManager->>ADB : adb devices -l
ADB-->>DeviceManager : 设备列表
DeviceManager->>DB : update_or_create 设备
DB-->>DeviceManager : 设备记录
DeviceManager-->>DeviceViews : 设备信息
DeviceViews-->>Client : 设备列表
```

**图表来源**
- [device_views.py:44-97](file://apps/app_automation/views/device_views.py#L44-L97)
- [device_manager.py:47-117](file://apps/app_automation/managers/device_manager.py#L47-L117)

#### 设备锁定机制

设备锁定采用时间戳控制，防止资源长时间占用：

```mermaid
flowchart TD
Start([设备锁定请求]) --> CheckLock{"设备是否已锁定?"}
CheckLock --> |否| SetLocked["设置状态为锁定<br/>记录锁定用户和时间"]
CheckLock --> |是| CheckUser{"是否同一用户?"}
CheckUser --> |是| SetLocked
CheckUser --> |否| ReturnError["返回错误：设备已被锁定"]
SetLocked --> SetMaxTime["设置最大分配时间"]
SetMaxTime --> SaveDB["保存到数据库"]
SaveDB --> LockSuccess["锁定成功"]
ReturnError --> End([结束])
LockSuccess --> End
```

**图表来源**
- [models.py:121-141](file://apps/app_automation/models.py#L121-L141)
- [device_views.py:98-135](file://apps/app_automation/views/device_views.py#L98-L135)

**章节来源**
- [device_views.py:44-135](file://apps/app_automation/views/device_views.py#L44-L135)
- [device_manager.py:47-117](file://apps/app_automation/managers/device_manager.py#L47-L117)
- [models.py:121-141](file://apps/app_automation/models.py#L121-L141)

### UI Flow 执行引擎

#### 执行流程设计

UI Flow 执行器将 JSON 配置转换为 Airtest 动作序列：

```mermaid
sequenceDiagram
participant Client as 客户端
participant UiFlowRunner as UI Flow执行器
participant Airtest as Airtest引擎
participant Device as 测试设备
participant DB as 数据库
Client->>UiFlowRunner : run(ui_flow, variables)
UiFlowRunner->>UiFlowRunner : 初始化上下文
loop 遍历每个步骤
UiFlowRunner->>UiFlowRunner : 渲染变量和参数
UiFlowRunner->>Airtest : 执行动作
Airtest->>Device : 发送操作指令
Device-->>Airtest : 返回执行结果
Airtest-->>UiFlowRunner : 动作结果
UiFlowRunner->>DB : 更新执行进度
end
UiFlowRunner-->>Client : 执行结果
```

**图表来源**
- [ui_flow_runner.py:87-171](file://apps/app_automation/runners/ui_flow_runner.py#L87-L171)

#### 变量管理系统

支持多作用域变量管理，包括全局变量、局部变量和输出变量：

```mermaid
classDiagram
class 变量上下文 {
+JSON 全局变量
+JSON 局部变量
+JSON 输出变量
+_set_variable(name, value, scope)
+_get_variable(name, scope)
+_render_value(value)
}
class 变量作用域 {
<<enumeration>>
GLOBAL : 全局作用域
LOCAL : 局部作用域
OUTPUTS : 输出作用域
}
变量上下文 --> 变量作用域 : 使用
```

**图表来源**
- [ui_flow_runner.py:172-218](file://apps/app_automation/runners/ui_flow_runner.py#L172-L218)

**章节来源**
- [ui_flow_runner.py:87-171](file://apps/app_automation/runners/ui_flow_runner.py#L87-L171)
- [ui_flow_runner.py:172-218](file://apps/app_automation/runners/ui_flow_runner.py#L172-L218)

### 组件库管理系统

#### 组件包导入流程

```mermaid
flowchart TD
Start([上传组件包]) --> ParseManifest["解析清单文件<br/>JSON/YAML"]
ParseManifest --> ValidateFormat{"格式验证"}
ValidateFormat --> |失败| ReturnError["返回错误"]
ValidateFormat --> |成功| IterateComponents["遍历组件列表"]
IterateComponents --> CheckType{"检查组件类型"}
CheckType --> |缺失| AddError["记录错误"]
CheckType --> |存在| GetDefaults["提取默认字段"]
GetDefaults --> CreateOrUpdate["创建或更新组件"]
CreateOrUpdate --> NextComponent{"还有组件?"}
NextComponent --> |是| IterateComponents
NextComponent --> |否| CreatePackage["创建组件包记录"]
CreatePackage --> Success["导入完成"]
AddError --> Success
ReturnError --> End([结束])
Success --> End
```

**图表来源**
- [component_views.py:171-257](file://apps/app_automation/views/component_views.py#L171-L257)

**章节来源**
- [component_views.py:171-257](file://apps/app_automation/views/component_views.py#L171-L257)

### 测试执行调度系统

#### 异步任务执行流程

```mermaid
sequenceDiagram
participant Scheduler as 调度器
participant Celery as Celery任务队列
participant Task as 执行任务
participant Device as 设备管理器
participant TestExecutor as 测试执行器
participant WebSocket as WebSocket推送
Scheduler->>Celery : execute_app_test_task()
Celery->>Task : 创建任务实例
Task->>Device : 锁定测试设备
Device-->>Task : 设备锁定成功
Task->>TestExecutor : run_tests()
TestExecutor->>WebSocket : 发送执行状态
TestExecutor-->>Task : 返回执行结果
Task->>Device : 释放测试设备
Task-->>Celery : 任务完成
Celery-->>Scheduler : 任务状态更新
```

**图表来源**
- [tasks.py:192-353](file://apps/app_automation/tasks.py#L192-L353)

**章节来源**
- [tasks.py:192-353](file://apps/app_automation/tasks.py#L192-L353)

## 依赖分析

### 数据模型依赖关系

```mermaid
erDiagram
APP_DEVICES {
string device_id PK
string name
string status
string android_version
string connection_type
string ip_address
integer port
datetime locked_at
integer max_allocation_time
json device_specs
datetime created_at
datetime updated_at
}
APP_ELEMENTS {
integer id PK
string name
string element_type
json tags
json config
json resolution_configs
integer usage_count
datetime last_used_at
boolean is_active
datetime created_at
datetime updated_at
}
APP_COMPONENTS {
integer id PK
string name
string type UK
string category
text description
json schema
json default_config
boolean enabled
integer sort_order
datetime created_at
datetime updated_at
}
APP_CUSTOM_COMPONENTS {
integer id PK
string name
string type UK
text description
json schema
json default_config
json steps
boolean enabled
integer sort_order
datetime created_at
datetime updated_at
}
APP_TEST_CASES {
integer id PK
string name
text description
json ui_flow
json variables
integer timeout
integer retry_count
datetime created_at
datetime updated_at
}
APP_TEST_EXECUTIONS {
integer id PK
string status
string result
string task_id
integer progress
datetime started_at
datetime finished_at
float duration
string report_path
text error_message
integer total_steps
integer passed_steps
integer failed_steps
datetime created_at
datetime updated_at
}
APP_DEVICES ||--o{ APP_TEST_EXECUTIONS : 使用
APP_ELEMENTS ||--o{ APP_TEST_CASES : 被引用
APP_COMPONENTS ||--o{ APP_CUSTOM_COMPONENTS : 组合
APP_TEST_CASES ||--o{ APP_TEST_EXECUTIONS : 执行
```

**图表来源**
- [models.py:65-835](file://apps/app_automation/models.py#L65-L835)

### 外部依赖关系

```mermaid
graph TB
subgraph "外部系统"
ADB[ADB调试桥]
Airtest[Airtest框架]
Allure[Allure报告]
EasyOCR[OCR识别]
Celery[Celery任务队列]
Channels[Django Channels]
end
subgraph "内部模块"
DeviceManager[设备管理器]
UiFlowRunner[UI Flow执行器]
TestExecutor[测试执行器]
Tasks[异步任务]
end
DeviceManager --> ADB
UiFlowRunner --> Airtest
TestExecutor --> Allure
UiFlowRunner --> EasyOCR
Tasks --> Celery
Tasks --> Channels
```

**图表来源**
- [device_manager.py:1-231](file://apps/app_automation/managers/device_manager.py#L1-L231)
- [ui_flow_runner.py:1-800](file://apps/app_automation/runners/ui_flow_runner.py#L1-L800)
- [test_executor.py:1-389](file://apps/app_automation/executors/test_executor.py#L1-L389)
- [tasks.py:1-575](file://apps/app_automation/tasks.py#L1-L575)

**章节来源**
- [models.py:1-835](file://apps/app_automation/models.py#L1-L835)

## 性能考虑

### 设备资源管理

1. **设备锁定超时机制**：默认最大分配时间为 8 小时，防止设备长时间被占用
2. **自动释放过期设备**：定期检查并释放超过最大分配时间的设备
3. **并发控制**：设备状态机确保同一时间只有一个用户可以锁定设备

### 执行性能优化

1. **进度计算策略**：步骤执行占 80% 进度，预留 10% 给环境准备，10% 给报告生成
2. **异步任务处理**：使用 Celery 进行异步执行，避免阻塞主线程
3. **WebSocket 实时更新**：通过 Channels 实现执行状态的实时推送

### 存储优化

1. **索引设计**：为常用查询字段建立数据库索引
2. **JSON 字段存储**：灵活存储配置信息，减少表结构变更频率
3. **文件分离存储**：截图和报告文件独立于数据库存储

## 故障排除指南

### 设备连接问题

**常见问题及解决方案**：

1. **设备离线状态**
   - 检查 ADB 服务是否正常运行
   - 验证设备连接方式（USB/网络）
   - 确认防火墙设置允许 ADB 连接

2. **设备锁定冲突**
   - 检查设备锁定用户是否仍在使用
   - 等待锁定超时自动释放
   - 手动释放过期锁定的设备

3. **权限问题**
   - 确认用户具有设备管理权限
   - 检查设备是否被其他用户锁定

### 执行失败诊断

**执行失败的常见原因**：

1. **Airtest 环境配置错误**
   - 检查 AirtestBase 初始化参数
   - 验证设备连接状态
   - 确认应用包名正确

2. **UI Flow 配置错误**
   - 验证元素 ID 是否存在且启用
   - 检查选择器配置是否正确
   - 确认变量引用是否有效

3. **资源不足**
   - 检查设备内存和存储空间
   - 确认测试设备可用性
   - 验证网络连接稳定性

**章节来源**
- [device_views.py:98-135](file://apps/app_automation/views/device_views.py#L98-L135)
- [tasks.py:316-353](file://apps/app_automation/tasks.py#L316-L353)
- [airtest_base.py:57-115](file://apps/app_automation/utils/airtest_base.py#L57-L115)

## 结论

APP 自动化数据模型设计充分考虑了移动测试的特殊需求，通过合理的分层架构和严格的状态管理，实现了设备资源的有效利用和测试执行的可靠性。核心特点包括：

1. **完整的生命周期管理**：从设备发现到测试执行的全流程数据追踪
2. **灵活的配置管理**：支持 JSON 字段存储，适应不断变化的测试需求
3. **强大的扩展性**：组件库系统支持自定义组件和包管理
4. **可靠的并发控制**：设备锁定机制确保资源使用的安全性
5. **完善的监控体系**：进度跟踪、状态推送、日志记录形成完整的监控链路

该设计为大规模移动自动化测试提供了坚实的数据基础，能够满足企业级应用的测试需求。