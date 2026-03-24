---
name: git
description: 提供 Git 常用操作能力，包括 clone、checkout、commit、push 等。
---

# Git 技能

## 快捷命令

| 命令 | 说明 |
|------|------|
| `clone <项目> [目录]` | 克隆项目（默认同级目录） |
| `checkout <项目> <分支> [目录]` | 切换分支（无项目自动克隆） |
| `list` | 列出所有可用项目 |
| `mr [目标分支] [标题] [描述]` | 创建 Merge Request（默认目标: master，标题可自动提取） |

执行脚本：`scripts/git.sh <command> [args]`

## 核心工作流

### Clone 克隆仓库

**快捷克隆**：读取 `references/projects.yml` 匹配项目

```bash
./scripts/git.sh clone fengqun-chat                    # 克隆到同级目录
./scripts/git.sh clone fengqun-chat /tmp/repos         # 克隆到指定目录
```

**通用克隆**（原生 Git）：

| 命令 | 说明 |
|------|------|
| `git clone <repo-url> [目标目录]` | 克隆仓库 |
| `git clone <repo-url> --branch <branch>` | 克隆指定分支 |
| `git clone <repo-url> --depth 1` | 浅克隆 |

### Checkout 切换分支

**快捷切换**：自动检查项目是否存在，不存在则先克隆

```bash
./scripts/git.sh checkout fengqun-chat master           # 切换分支（默认同级目录）
./scripts/git.sh checkout fengqun-chat master /tmp/repos # 指定目录
```

**手动切换**（原生 Git）：

| 命令 | 说明 |
|------|------|
| `git checkout <branch>` | 切换到已有分支 |
| `git checkout -b <new-branch>` | 创建并切换 |
| `git checkout -b <new-branch> origin/<branch>` | 基于远程分支创建 |
| `git switch <branch>` | 现代写法（Git 2.23+） |

⚠️ 切换前若有未提交改动，先 stash 或 commit

### Commit 提交代码

**标准流程**：
```bash
git status                          # 查看改动
git diff                            # 查看具体差异
git add <file>                      # 添加指定文件
git add .                           # 添加所有改动
git commit -m "<message>"           # 提交
```

**提交信息规范**（Conventional Commits）：
```
<type>(<scope>): <subject>
```

| Type | 说明 |
|------|------|
| feat | 新功能 |
| fix | 修复问题 |
| refactor | 重构代码 |
| perf | 性能优化 |
| test | 测试相关 |
| docs | 文档更新 |
| chore | 构建/工具改动 |
| style | 代码格式 |

示例：`feat(chat): 新增群组消息撤回功能`

**修改最后一次提交**：

| 场景 | 命令 |
|------|------|
| 修改提交信息 | `git commit --amend -m "<new-message>"` |
| 追加文件不改信息 | `git commit --amend --no-edit` |

### Push 推送代码

| 命令 | 说明 |
|------|------|
| `git push` | 推送当前分支 |
| `git push origin <branch>` | 推送到指定远程分支 |
| `git push -u origin <branch>` | 推送并设置上游跟踪 |
| `git push --force-with-lease` | 安全强推（覆盖前检查远端） |

⚠️ **禁止** `git push --force` 直接强推 main/master，务必用 `--force-with-lease`

### 完整提交推送流程

```bash
git status
git add .
git commit -m "feat(module): 描述改动内容"
git pull --rebase origin <branch>   # 拉取最新并变基，减少无用 merge commit
git push origin <branch>
```

### 创建 Merge Request

**执行 `mr` 命令时，AI 处理 GITLAB_TOKEN 流程**：

| 步骤 | 操作 |
|------|------|
| 1 | 使用 `search_memory` 检索 `GITLAB_TOKEN`（分类: `user_info`） |
| 2 | 记忆中有 Token → 直接使用 |
| 3 | 记忆中无 Token → **停止执行**，询问用户提供 GitLab Personal Access Token（需 `api` 权限） |
| 4 | 用户使用 `update_memory` 保存 Token 后继续 |

**快捷创建**：

```bash
./scripts/git.sh mr                              # 提MR到master，标题自动提取
./scripts/git.sh mr develop                      # 提MR到develop
./scripts/git.sh mr master "指定标题"            # 自定义标题
./scripts/git.sh mr master "指定标题" "详细描述" # 带描述
```

脚本自动处理：
- 目标分支未指定时，默认为 `master`
- 标题未指定时，自动从 `git log -1` 提取最新提交信息
- 从 `git remote get-url origin` 解析 GitLab host 和项目路径
- 获取当前 HEAD 作为源分支
- 以 `GITLAB_TOKEN=<token>` 方式调用 GitLab API 创建 MR

**AI 调用脚本示例**：
```bash
GITLAB_TOKEN=<token> ./scripts/git.sh mr [target_branch] [title] [description]
```

**手动通过浏览器创建**：
```
https://<gitlab-host>/<group>/<project>/-/merge_requests/new?merge_request[source_branch]=<源分支>&merge_request[target_branch]=<目标分支>
```

## 常用辅助命令

| 命令 | 说明 |
|------|------|
| `git log --oneline -10` | 查看最近10条提交 |
| `git branch -a` | 查看所有分支（含远程） |
| `git remote -v` | 查看远程仓库地址 |
| `git fetch --all` | 拉取所有远程信息 |
| `git diff HEAD~1` | 对比上一个提交的差异 |

## 参考文档

- 项目映射配置：`references/projects.yml`
