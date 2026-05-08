---
name: "github-cli-batch-repo-setup-with-token-auth"
description: "使用 GitHub CLI 和 Personal Access Token 批量创建和推送多个仓库的完整流程。适用于需要为多个项目或代理工作区快速开启版本管理的场景。当用户提到「批量创建 GitHub 仓库」「多个项目推送到 GitHub」「代理工作区版本管理」「GitHub CLI 登录」「PAT 认证」「token 持久化」「多仓库初始化」「git 批量推送」「敏感信息清理后推送」或描述需要「把多个文件夹都推到 GitHub」「给所有项目开启 git」「统一管理多个代码库」时使用此技能。"
metadata: { "openclaw": { "emoji": "🔐" } }
---

# GitHub CLI 批量仓库创建与 Token 认证配置

帮助你使用 GitHub CLI 和 Personal Access Token 完成账号认证、token 持久化配置，并批量为多个工作区创建 GitHub 仓库、清理敏感信息、推送代码。

## 适用场景

- 需要为多个项目或代理工作区快速开启 GitHub 版本管理
- 想要在多个环境（如多个代理进程）间共享 GitHub 认证状态
- 遇到 PAT 权限不足导致的仓库创建或推送失败
- 推送前需要检测和清理代码中的 API Key、密码等敏感信息
- git 全局配置导致的代理冲突问题（如 gh-proxy 只读代理阻断 push）

## 操作步骤

### 1. 生成具有正确权限的 Personal Access Token

GitHub CLI 需要 PAT 进行认证，且必须具有 `repo` 权限才能创建仓库和推送代码。

**生成步骤：**
1. 登录 GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. 点击 "Generate new token (classic)"
3. 勾选 **`repo`** 权限（完整仓库访问权限）
4. 生成后保存 token（格式如 `ghp_xxxxx`）

**为什么需要 repo 权限：** 只读权限的 token（如 `github_pat_` 开头的某些 token）只能查看仓库，无法创建仓库或推送代码。

### 2. 使用 Token 登录 GitHub CLI

```bash
# 使用 token 登录（非交互式）
echo "ghp_YOUR_TOKEN_HERE" | gh auth login --with-token

# 验证登录状态
gh auth status
```

**为什么用 --with-token：** 避免交互式 OAuth 流程，适合自动化场景和无浏览器环境。

### 3. Token 持久化配置（系统级共享）

如果需要在多个进程或代理间共享认证状态，将 token 写入系统环境变量：

```bash
# 写入系统级环境变量（所有用户和进程可见）
echo 'GITHUB_TOKEN="ghp_YOUR_TOKEN_HERE"' | sudo tee -a /etc/environment

# 或写入当前用户配置（仅当前用户可见）
echo 'export GITHUB_TOKEN="ghp_YOUR_TOKEN_HERE"' >> ~/.bashrc
source ~/.bashrc
```

**为什么选择 /etc/environment：** 系统级配置对所有进程生效，适合多代理共享场景。`~/.bashrc` 只对当前用户的交互式 shell 生效。

### 4. 批量创建 GitHub 仓库

先识别需要版本管理的工作区，然后并行创建仓库：

```bash
# 并行创建多个仓库（public）
gh repo create workspace-general-agent --public &
gh repo create workspace-stock-analyst-agent --public &
gh repo create workspace-writer-agent --public &
gh repo create workspace-cognitive-agent --public &
gh repo create workspace-tech-explorer-agent --public &
wait
```

**为什么并行执行：** 创建仓库是网络 I/O 操作，并行可显著提速。使用 `&` 后台执行，`wait` 等待所有任务完成。

### 5. 敏感信息检测与清理

推送前必须检查代码中是否包含 API Key、密码、token 等敏感信息。

**检测方法：**
```bash
# 搜索常见敏感信息模式
grep -r "api_key\|API_KEY\|password\|token\|secret" . --include="*.json" --include="*.md"
```

**清理方法：**
在 `.gitignore` 中排除包含敏感信息的目录或文件：

```gitignore
# 排除可能包含敏感信息的目录
memory/
.dreams/
data-capsules/
*.env
credentials.json
```

**为什么要清理：** GitHub 会自动扫描推送内容，检测到 secret 会阻止推送并发送警告。提前清理避免泄露和推送失败。

### 6. 初始化 Git 并推送代码

对每个工作区执行：

```bash
cd /path/to/workspace
git init
git add .
git commit -m "Initial commit: workspace setup"

# 添加 remote（使用 HTTPS）
git remote add origin "https://github.com/username/repo-name.git"

# 推送到 GitHub
git push -u origin master
```

**如果有多个分支需要推送：**
```bash
git push origin branch-name-1
git push origin branch-name-2
```

### 7. 排查 git 全局配置冲突

如果推送时遇到网络超时或连接挂死，检查 git 全局配置：

```bash
# 查看全局配置
git config --global --list | grep url

# 如果发现类似配置（将 GitHub 重定向到只读代理）
# url.https://gh-proxy.com/https://github.com.insteadof=https://github.com

# 移除该配置
git config --global --unset url."https://gh-proxy.com/https://github.com".insteadOf
```

**为什么会冲突：** 某些代理服务（如 gh-proxy）只支持 git fetch/clone，不支持 push。全局配置会导致所有 push 操作被重定向到只读代理。

## 常见问题与解决方案

### ❌ Token 权限不足
**现象：** `gh repo create` 或 `git push` 报错 `Resource not accessible by personal access token`

**原因：** 使用的 PAT 缺少 `repo` 权限（可能只有只读权限）

**✅ 解决方案：** 重新生成 PAT 并勾选 `repo` 权限，然后重新登录：
```bash
echo "ghp_NEW_TOKEN" | gh auth login --with-token
```

### ❌ 推送时检测到 secret
**现象：** `git push` 被 GitHub 阻止，提示 `secret scanning` 检测到敏感信息

**原因：** 代码中包含 API Key、密码等敏感信息（常见位置：`.dreams/`、`memory/`、配置文件）

**✅ 解决方案：**
1. 在 `.gitignore` 中排除敏感目录
2. 从 git 历史中移除已提交的敏感文件：
```bash
git rm --cached path/to/sensitive-file
git commit -m "Remove sensitive data"
```

### ❌ git push 连接超时或挂死
**现象：** `git push` 卡在 `Writing objects` 或 TLS 握手后无响应

**原因：** git 全局配置将 GitHub 流量重定向到只读代理（如 gh-proxy）

**✅ 解决方案：** 移除全局代理配置：
```bash
git config --global --unset url."https://gh-proxy.com/https://github.com".insteadOf
```

### ❌ 推送大文件或大量文件超时
**现象：** 推送包含大量文件（如 data-capsules/ 目录）时超时

**原因：** 单次推送数据量过大（如 896MB），网络传输超时

**✅ 解决方案：**
1. 在 `.gitignore` 中排除大文件目录
2. 如果必须推送，考虑使用 Git LFS：
```bash
git lfs install
git lfs track "*.bin"
git add .gitattributes
```

## 关键配置示例

### .gitignore 模板（排除敏感信息）

```gitignore
# 敏感信息目录
memory/
.dreams/
data-capsules/

# 环境变量和凭证
.env
.env.local
credentials.json
secrets.yaml

# API Keys 和 Token
*_key.txt
*_token.txt
*.pem
*.key
```

### Token 持久化配置

**系统级（/etc/environment）：**
```bash
GITHUB_TOKEN="ghp_YOUR_TOKEN_HERE"
```

**用户级（~/.bashrc）：**
```bash
export GITHUB_TOKEN="ghp_YOUR_TOKEN_HERE"
```

## 环境要求

- **GitHub CLI：** 需要安装 `gh` 命令行工具
  ```bash
  # Debian/Ubuntu
  sudo apt install gh
  
  # macOS
  brew install gh
  ```
- **Git：** 版本 2.x 或更高
- **网络：** 能够访问 GitHub API 和 git 协议（HTTPS 或 SSH）
- **权限：** 如果需要系统级 token 持久化，需要 sudo 权限

## 安全建议

1. **立即轮换暴露的凭证：** 如果 PAT 或密码在对话中暴露，立即在 GitHub Settings 中撤销并重新生成
2. **开启两步验证（2FA）：** 在 GitHub Settings → Security 中启用
3. **限制 Token 权限：** 只授予必要的权限（如只需推送代码，只勾选 `repo`）
4. **定期轮换 Token：** 建议每 90 天更换一次 PAT
5. **考虑使用 GitHub App：** 对于生产环境，GitHub App 比 PAT 更安全（支持细粒度权限和审计日志）

## Companion files

- `scripts/github_batch_repo_setup.sh` — automation script
- `scripts/cleanup_git_proxy_config.sh` — automation script
- `scripts/detect_secrets.sh` — automation script
- `references/github-pat-permissions-reference.md` — reference documentation
- `references/github-secret-scanning-reference.md` — reference documentation
- `references/git-global-config-proxy-conflicts.md` — reference documentation