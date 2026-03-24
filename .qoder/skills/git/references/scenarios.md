# Git 场景与异常处理

## 目录
- [冲突处理](#冲突处理)
- [撤销操作](#撤销操作)
- [分支管理](#分支管理)
- [远程仓库管理](#远程仓库管理)
- [常见错误处理](#常见错误处理)

---

## 冲突处理

### Pull/Merge 冲突
```bash
git pull                        # 出现冲突后
# 手动编辑冲突文件，解决 <<<<<<< / ======= / >>>>>>> 标记
git add <resolved-file>
git commit                      # 完成合并提交
```

### Rebase 冲突
```bash
git pull --rebase
# 出现冲突后解决文件
git add <resolved-file>
git rebase --continue           # 继续 rebase
# 或放弃 rebase
git rebase --abort
```

---

## 撤销操作

| 场景 | 命令 |
|------|------|
| 撤销工作区改动（未 add） | `git checkout -- <file>` 或 `git restore <file>` |
| 取消 add（撤回暂存区） | `git reset HEAD <file>` 或 `git restore --staged <file>` |
| 撤销最后一次 commit（保留改动） | `git reset --soft HEAD~1` |
| 撤销最后一次 commit（丢弃改动） | `git reset --hard HEAD~1` |
| 回滚某个 commit（生成反向提交） | `git revert <commit-hash>` |

⚠️ `--hard` 操作不可恢复，谨慎使用。

---

## 分支管理

```bash
git branch <new-branch>             # 创建分支（不切换）
git branch -d <branch>              # 删除已合并分支
git branch -D <branch>              # 强制删除分支
git push origin --delete <branch>   # 删除远程分支
git branch -m <old> <new>           # 重命名分支
```

### 合并分支
```bash
git merge <branch>                  # 合并（保留历史）
git merge --squash <branch>         # 压缩合并（所有改动变一个提交）
git rebase <base-branch>            # 变基（线性历史）
```

---

## 远程仓库管理

```bash
git remote add origin <url>         # 添加远程仓库
git remote set-url origin <new-url> # 修改远程地址
git remote remove <name>            # 删除远程仓库
git fetch origin                    # 拉取远程信息（不合并）
git pull origin <branch>            # 拉取并合并
```

---

## 常见错误处理

### rejected - non-fast-forward
```bash
# 原因：远端有新提交
git pull --rebase origin <branch>
git push origin <branch>
```

### Permission denied (publickey)
```bash
# 检查 SSH Key
ssh -T git@github.com
# 若失败，生成并添加 SSH Key
ssh-keygen -t ed25519 -C "your_email"
cat ~/.ssh/id_ed25519.pub   # 复制到 GitHub/GitLab SSH Keys
```

### detached HEAD
```bash
# 当前处于游离 HEAD 状态，切回分支
git checkout <branch-name>
# 或保存当前状态为新分支
git checkout -b <new-branch>
```

### 误删文件恢复
```bash
git checkout HEAD -- <file>         # 从最新提交恢复
git show <commit>:<file> > <file>   # 从指定提交恢复
```
