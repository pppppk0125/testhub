#!/bin/bash
# Git 技能脚本 - 提供确定性 Git 操作
# 用法: git.sh <command> [args]

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECTS_FILE="$SCRIPT_DIR/../references/projects.yml"
# 当前工程根目录：脚本位于 .qoder/skills/git/scripts，往上4级
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../../.." && pwd)"
# 默认克隆目录：当前工程的父目录（同级目录）
DEFAULT_PROJECTS_DIR="$(dirname "$PROJECT_ROOT")"

# 显示帮助
show_help() {
    echo "Git 技能脚本"
    echo ""
    echo "用法: git.sh <command> [args]"
    echo ""
    echo "命令:"
    echo "  clone <项目> [目录]                克隆项目（默认同级 projects 目录）"
    echo "  checkout <项目> <分支> [目录]      切换分支（无项目时自动克隆）"
    echo "  list                               列出所有可用项目"
    echo "  mr [目标分支] [标题] [描述]        创建 Merge Request（需设置 GITLAB_TOKEN，默认目标分支: master）"
    echo "  help                               显示帮助信息"
    echo ""
    echo "示例:"
    echo "  git.sh clone fengqun-chat                         # 克隆到同级目录"
    echo "  git.sh clone fengqun-chat /tmp/repos              # 克隆到指定目录"
    echo "  git.sh mr                                           # 提MR到master（标题自动提取）"
    echo "  git.sh mr develop                               # 提MR到develop"
    echo "  git.sh mr master \"feat: 新功能\"                # 指定标题"
    echo "  git.sh mr master \"feat: 新功能\" \"详细描述\"     # 带描述"
}

# 解析 YAML 配置文件，返回 项目标识|项目名|URL
# YAML 格式：层级结构即为 group 路径
get_repo_url() {
    local identifier="$1"
    local result
    result=$(parse_yaml | grep "^${identifier}|" | head -1)
    if [[ -n "$result" ]]; then
        echo "$result"
    fi
}

# 解析 YAML 文件，输出格式：项目标识|项目名|URL
parse_yaml() {
    awk '
    BEGIN { 
        group[0]=""; level=0 
    }
    /^[^#]/ && /:$/ {
        # 计算缩进层级
        match($0, /^[ ]*/)
        indent = RLENGTH / 2
        
        # 提取 key（去掉冒号）
        key = $0
        sub(/^[ ]*/, "", key)
        sub(/:$/, "", key)
        
        # 更新 group 路径
        group[indent] = key
        level = indent
    }
    /^[^#]/ && !/:$/ && /[a-zA-Z0-9_-]+:/ {
        # 项目行：key: value
        match($0, /^[ ]*/)
        indent = RLENGTH / 2
        
        # 提取项目标识和名称
        line = $0
        sub(/^[ ]*/, "", line)
        split(line, parts, ":")
        project_id = parts[1]
        gsub(/^[ ]+|[ ]+$/, "", project_id)
        name = parts[2]
        if (name) gsub(/^[ ]+|[ ]+$/, "", name)
        
        # 构建 group 路径
        gpath = ""
        for (i = 0; i <= indent; i++) {
            if (group[i] != "") {
                gpath = (gpath == "" ? group[i] : gpath "/" group[i])
            }
        }
        
        # 输出：项目标识|项目名|URL
        url = "https://git.ifengqun.com/" gpath "/" project_id ".git"
        print project_id "|" name "|" url
    }
    ' "$PROJECTS_FILE"
}

# 克隆项目
clone_project() {
    local identifier="$1"
    local target_base="${2:-$DEFAULT_PROJECTS_DIR}"
    local result
    
    result=$(get_repo_url "$identifier")
    if [[ -z "$result" ]]; then
        echo "❌ 未找到项目: $identifier"
        echo "请检查 references/projects.yml 中的项目标识是否正确"
        exit 1
    fi
    
    local project_id="${result%%|*}"
    local rest="${result#*|}"
    local name="${rest%%|*}"
    local repo_url="${rest#*|}"
    local target_dir="$target_base/$project_id"
    
    if [[ -d "$target_dir" ]]; then
        echo "✅ 项目已存在: $target_dir"
        return 0
    fi
    
    mkdir -p "$target_base"
    echo "📦 克隆项目: $repo_url -> $target_dir"
    git clone "$repo_url" "$target_dir"
    echo "✅ 克隆完成: $target_dir"
}

# 切换分支
checkout_branch() {
    local identifier="$1"
    local branch="$2"
    local target_base="${3:-$DEFAULT_PROJECTS_DIR}"
    
    if [[ -z "$identifier" || -z "$branch" ]]; then
        echo "❌ 用法: git.sh checkout <项目> <分支> [目录]"
        exit 1
    fi
    
    local result
    result=$(get_repo_url "$identifier")
    
    if [[ -z "$result" ]]; then
        echo "❌ 未找到项目: $identifier"
        exit 1
    fi
    
    local project_id="${result%%|*}"
    local project_dir="$target_base/$project_id"
    
    # 项目不存在则先克隆
    if [[ ! -d "$project_dir" ]]; then
        clone_project "$identifier" "$target_base"
    fi
    
    cd "$project_dir"
    
    # 检查是否有未提交改动
    if [[ -n $(git status --porcelain) ]]; then
        echo "⚠️  有未提交的改动，请先 stash 或 commit"
        git status -s
        exit 1
    fi
    
    # 切换分支
    if git rev-parse --verify "$branch" >/dev/null 2>&1; then
        git checkout "$branch"
    elif git rev-parse --verify "origin/$branch" >/dev/null 2>&1; then
        git checkout -b "$branch" "origin/$branch"
    else
        echo "❌ 分支不存在: $branch"
        echo "可用分支:"
        git branch -a
        exit 1
    fi
    
    echo "✅ 已切换到分支: $branch"
}

# 创建 Merge Request（GitLab）
# 用法: create_mr [目标分支] [标题] [描述] [token]
create_mr() {
    local target_branch="${1:-master}"
    local title="${2:-}"
    local description="${3:-}"
    local token="${4:-$GITLAB_TOKEN}"

    # 检查 token
    if [[ -z "$token" ]]; then
        echo "❌ 缺少 GITLAB_TOKEN，请通过参数传入或设置环境变量"
        exit 1
    fi

    # 获取远程仓库地址
    local remote_url
    remote_url=$(git remote get-url origin 2>/dev/null)
    if [[ -z "$remote_url" ]]; then
        echo "❌ 无法获取远程仓库地址，请确认在 Git 仓库中运行"
        exit 1
    fi

    # 解析 GitLab host 和 project path
    # 支持格式：https://git.example.com/group/subgroup/project.git
    local gitlab_host project_path
    if [[ "$remote_url" =~ ^https://([^/]+)/(.+)\.git$ ]]; then
        gitlab_host="https://${BASH_REMATCH[1]}"
        project_path="${BASH_REMATCH[2]}"
    elif [[ "$remote_url" =~ ^git@([^:]+):(.+)\.git$ ]]; then
        gitlab_host="https://${BASH_REMATCH[1]}"
        project_path="${BASH_REMATCH[2]}"
    else
        echo "❌ 无法解析远程仓库地址: $remote_url"
        exit 1
    fi

    # URL 编码 project path（将 / 替换为 %2F）
    local encoded_path
    encoded_path=$(echo "$project_path" | sed 's|/|%2F|g')

    # 获取当前分支
    local source_branch
    source_branch=$(git rev-parse --abbrev-ref HEAD)
    if [[ "$source_branch" == "HEAD" ]]; then
        echo "❌ 当前处于 detached HEAD 状态，无法创建 MR"
        exit 1
    fi

    # 标题未指定时，自动从最新 commit 提取
    if [[ -z "$title" ]]; then
        title=$(git log -1 --pretty=format:"%s")
        echo "ℹ️  标题自动提取自最新提交: $title"
    fi

    echo "📋 创建 Merge Request:"
    echo "   源分支: $source_branch"
    echo "   目标分支: $target_branch"
    echo "   标题: $title"

    # 构建请求体
    local post_data
    post_data=$(printf '{"source_branch":"%s","target_branch":"%s","title":"%s","description":"%s"}' \
        "$source_branch" "$target_branch" "$title" "$description")

    # 调用 GitLab API
    local response
    response=$(curl --silent --write-out "\n%{http_code}" --request POST \
        --header "PRIVATE-TOKEN: $token" \
        --header "Content-Type: application/json" \
        --data "$post_data" \
        "${gitlab_host}/api/v4/projects/${encoded_path}/merge_requests")

    local http_code body
    http_code=$(echo "$response" | tail -1)
    body=$(echo "$response" | sed '$d')

    if [[ "$http_code" == "201" ]]; then
        local mr_url mr_iid
        mr_url=$(echo "$body" | grep -o '"web_url":"[^"]*"' | head -1 | cut -d'"' -f4)
        mr_iid=$(echo "$body" | grep -o '"iid":[0-9]*' | head -1 | cut -d':' -f2)
        echo "✅ MR 创建成功！"
        echo "   MR 编号: !${mr_iid}"
        echo "   链接: $mr_url"
    elif [[ "$http_code" == "409" ]]; then
        echo "⚠️  MR 已存在（该分支已有指向 $target_branch 的 MR）"
        echo "$body" | grep -o '"web_url":"[^"]*"' | head -1 | cut -d'"' -f4
    elif [[ "$http_code" == "401" ]]; then
        echo "❌ Token 无效或已过期，请重新设置 GITLAB_TOKEN"
        exit 1
    else
        echo "❌ 创建失败（HTTP $http_code）"
        echo "$body"
        exit 1
    fi
}

# 列出项目
list_projects() {
    echo "可用项目:"
    echo ""
    parse_yaml | while IFS='|' read -r project_id name url; do
        printf "  %-30s %s\n" "$project_id" "$name"
    done
}

# 主入口
case "${1:-help}" in
    clone)
        clone_project "$2" "$3"
        ;;
    checkout)
        checkout_branch "$2" "$3" "$4"
        ;;
    list)
        list_projects
        ;;
    mr)
        create_mr "$2" "$3" "$4" "$5"
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "❌ 未知命令: $1"
        show_help
        exit 1
        ;;
esac
