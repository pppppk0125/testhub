---
version: "{git-short-hash}"  # Git commit short hash
last_updated: "{YYYY-MM-DD}"
change_type: "新增"
source_project: "{project-name}"
git_commit: "{git-full-hash}"
git_branch: "{git-branch}"
---

# {域名}

## 变更记录

| 版本(Git) | 日期 | 变更类型 | 变更内容 | Commit |
|-----------|------|----------|----------|--------|
| {git-short-hash} | {YYYY-MM-DD} | 新增 | 初始版本 | {git-short-hash} |

## 概述

{业务领域职责描述，一句话概括核心职责}

## 相关流程

| 流程 | 文档路径 | 说明 |
|------|----------|------|
| {流程1} | [{流程1}](../flow/{domain}/{流程1}.md) | {说明} |
| {流程2} | [{流程2}](../flow/{domain}/{流程2}.md) | {说明} |

## 相关规则

| 规则 | 文档路径 | 说明 |
|------|----------|------|
| {规则1} | [{规则1}](../rule/{domain}/{规则1}.md) | {说明} |

## 服务架构

| 服务模块 | 说明 |
|---------|------|
| {service-name} | {服务职责描述} |
| {service-name}-api | API接口定义 |
| {service-name}-data | 数据层处理 |

## 核心实体

### {主表名}表 ({table_name})

| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT | 主键ID |
| code | VARCHAR(32) | 业务编码 |
| status | INT | 状态 |
| amount | BIGINT | 金额（分） |
| user_id | BIGINT | 用户ID |
| gmt_create | DATETIME | 创建时间 |
| gmt_modified | DATETIME | 更新时间 |
| is_delete | INT | 是否删除（0:未删除,1:已删除） |

### {明细表名}表 ({detail_table})

| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT | 主键 |
| {main}_id | BIGINT | 主表ID |
| {main}_code | VARCHAR(32) | 主表编码 |

### 状态枚举

```java
public enum {Domain}Status {
    TO_PROCESS(1, "待处理"),
    PROCESSING(2, "处理中"),
    COMPLETED(3, "已完成"),
    CANCELLED(8, "已取消");
    
    private final int code;
    private final String desc;
}
```

## 状态流转规则

```
待处理(1) → 处理中(2) → 已完成(3)
    ↓
 已取消(8)
```

### 特殊状态流转

| 场景 | 流转路径 |
|---------|----------|
| {场景1} | {特殊流转路径} |

## 业务规则

### {规则类别1}

- {规则描述1}
- {规则描述2}

### {规则类别2}

- {规则描述}

## 核心服务

### {服务名1}

**职责**：{一句话描述}

**处理流程**：
1. {步骤1}
2. {步骤2}
3. {步骤3}

### {服务名2}

**职责**：{一句话描述}

**处理流程**：
1. {步骤1}
2. {步骤2}

## 定时任务

| 任务 | 说明 | 执行频率 |
|------|------|----------|
| {JobName} | {任务描述} | {频率} |

## 外部集成

| 集成方 | 说明 | 通信方式 |
|--------|------|----------|
| {service} | {集成说明} | {HTTP/RPC/MQ} |

## 常见问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| {问题1} | {原因} | {解决方案} |
| {问题2} | {原因} | {解决方案} |
