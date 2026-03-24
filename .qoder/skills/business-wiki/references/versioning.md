# 版本管理与增量更新

## 增量更新策略

### 版本对比流程

```
1. 获取代码Git版本
   ├─ git rev-parse HEAD → 完整hash
   └─ git rev-parse --short HEAD → short hash（作为version）

2. 读取现有文档的git_commit
   ├─ 不存在 → 新增文档
   └─ 存在 → 对比commit hash

3. 判断变更类型
   ├─ git_commit == 当前commit → 无变更，跳过
   ├─ git_commit != 当前commit → 有变更，执行git diff
   └─ 文件不存在 → 新增

4. 分析变更内容（git diff {old_commit} {new_commit} -- {file}）
   ├─ 接口签名变更 → change_type=变更
   ├─ 实现逻辑变更 → change_type=变更
   └─ 注释/格式变更 → 可选跳过

5. 生成/更新文档
   ├─ version = 当前short hash
   ├─ git_commit = 当前完整hash
   ├─ change_type = 新增/变更
   └─ 追加变更记录

6. 更新域文档关联表
```

### 变更类型定义

| 变更类型 | 说明 | 版本递增 |
|----------|------|----------|
| 新增 | 新文档/新接口 | 1.0.0 |
| 变更 | 接口参数/逻辑变更 | x.x.+1 |
| 废弃 | 接口废弃 | 标记废弃，不删除 |
| 重构 | 重大结构调整 | x.+1.0 |

### 变更内容记录规范

| 字段 | 说明 | 示例 |
|------|------|------|
| 版本 | 新版本号 | 1.0.1 |
| 日期 | 变更日期 | 2026-03-16 |
| 变更类型 | 新增/变更/废弃 | 变更 |
| 变更内容 | 简要描述 | 增加库存预占步骤 |
| 关联代码变更 | 代码commit/PR | PR #123 |

### 变更记录数量规范

⚠️ **所有文档只保留最新的一条变更记录**

**正确做法**：
- 每次更新文档时，替换变更记录表中的原有记录
- 只保留当前版本的最新变更记录
- 通过Git history查看完整变更历史

**错误做法**：
- ❌ 保留多条历史变更记录
- ❌ 变更记录表超过1行数据

**示例**：

| 版本(Git) | 日期 | 变更类型 | 变更内容 | Commit |
|-----------|------|----------|----------|--------|
| a4491658 | 2026-03-16 | 变更 | 新增活动和优惠券过期流程文档 | a4491658 |

（✅ 正确：只保留最新的一条）

---

## Git 版本获取命令

| 用途 | 命令 | 示例输出 |
|------|------|----------|
| 完整hash | `git rev-parse HEAD` | a1b2c3d4e5f6... |
| Short hash | `git rev-parse --short HEAD` | a1b2c3d |
| 当前分支 | `git rev-parse --abbrev-ref HEAD` | master |
| 最近提交时间 | `git log -1 --format=%cd` | 2026-03-16 |
| 变更文件 | `git diff --name-only {old_commit}` | CartService.java |

---

## 文档版本标识

### Frontmatter 规范

```markdown
---
version: "a1b2c3d"  # Git commit short hash
last_updated: "2026-03-16"
change_type: "新增"  # 新增/变更/废弃
git_commit: "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0"
git_branch: "master"
---
```

### 变更记录表格

```markdown
## 变更记录

| 版本(Git) | 日期 | 变更类型 | 变更内容 | Commit |
|-----------|------|----------|----------|--------|
| a1b2c3d | 2026-03-16 | 新增 | 初始版本 | a1b2c3d |
```

---

## 根目录Wiki版本检查

### 检查现有Wiki文档

| 检查项 | 操作 | 结果 |
|--------|------|------|
| 域文档是否存在 | 读取 `wiki/domain/{域名}.md` | 存在 → 读取版本号；不存在 → 新增 |
| 流程文档是否存在 | 读取 `wiki/flow/{domain}/{流程}.md` | 存在 → 对比代码变更；不存在 → 新增 |
| 规则文档是否存在 | 读取 `wiki/rule/{domain}/{规则}.md` | 存在 → 对比代码变更；不存在 → 新增 |

### 版本变更判断逻辑

```
1. 获取代码最新Git版本
   - git rev-parse HEAD → 完整commit hash
   - git rev-parse --short HEAD → short hash（作为version）
   
2. 读取现有文档的git_commit
   - 如不存在 → 新增文档
   - 如存在 → 对比commit hash
   
3. 对比代码变更（git diff）
   - 接口文件变更 → 变更类型：变更
   - 实现逻辑变更 → 变更类型：变更
   - 无变更 → 跳过生成
   
4. 版本号使用Git short hash
   - 新增：version = 当前commit short hash
   - 变更：version = 当前commit short hash
   - 变更记录追加新行
```
