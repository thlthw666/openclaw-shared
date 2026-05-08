# GitHub Secret Scanning 参考

## 什么是 Secret Scanning

GitHub 会自动扫描推送到仓库的内容，检测已知格式的敏感信息（API keys、tokens、密码等）。检测到后会：
1. 阻止推送（push protection 开启时）
2. 发送警告邮件给仓库管理员
3. 在 Security 标签页显示告警

## 常见被检测的 Secret 类型

### API Keys
- OpenRouter API Key: `sk-or-v1-*`
- OpenAI API Key: `sk-*`
- AWS Access Key: `AKIA*`
- Google API Key: `AIza*`

### Tokens
- GitHub PAT: `ghp_*`, `github_pat_*`
- Slack Token: `xoxb-*`, `xoxp-*`
- JWT: `eyJ*` (base64 编码的 JSON)

### 数据库凭证
- 连接字符串中的密码
- 明文密码字段

## 推送被阻止的错误信息

```
remote: —— GitHub Personal Access Token ——————————————————————
remote:  locations:
remote:    - commit: abc123
remote:      path: memory/2026-04-13.md:42
remote: 
remote: —— OpenRouter API Key ——————————————————————————————
remote:  locations:
remote:    - commit: abc123
remote:      path: .dreams/short-term-recall.json:15
```

## 清理策略

### 1. 预防性排除（推荐）

在 `.gitignore` 中排除可能包含 secret 的目录：

```gitignore
# 排除可能包含敏感信息的目录
memory/
.dreams/
data-capsules/

# 排除配置文件
.env
.env.local
credentials.json
secrets.yaml

# 排除日志文件
*.log
logs/
```

### 2. 从暂存区移除

```bash
# 移除已 add 但未 commit 的文件
git reset HEAD path/to/file

# 或直接从暂存区删除
git rm --cached path/to/file
```

### 3. 从历史记录中移除

**如果 secret 已经被 commit：**

```bash
# 方法 1：修改最近一次 commit
git rm --cached path/to/file
git commit --amend --no-edit

# 方法 2：使用 git filter-repo（推荐，适合复杂场景）
pip install git-filter-repo
git filter-repo --path path/to/file --invert-paths

# 方法 3：使用 BFG Repo-Cleaner
java -jar bfg.jar --delete-files sensitive-file.json
```

**⚠️ 注意：** 修改历史记录后需要强制推送：
```bash
git push --force-with-lease origin branch-name
```

### 4. 撤销已泄露的 Secret

即使从 git 历史中删除，secret 仍可能被缓存或已被他人获取。必须：
1. 立即撤销或轮换泄露的 API key/token
2. 检查访问日志，确认是否被滥用
3. 更新应用配置，使用新的凭证

## 检测工具

### 本地扫描（推送前检查）

```bash
# 使用 gitleaks 扫描
gitleaks detect --source . --verbose

# 使用 trufflehog 扫描
trufflehog filesystem . --json

# 简单的 grep 检查
grep -r "api_key\|API_KEY\|password\|token\|secret" . \
  --include="*.json" \
  --include="*.md" \
  --include="*.yaml" \
  --exclude-dir="node_modules" \
  --exclude-dir=".git"
```

### GitHub 仓库扫描

1. 仓库 → Settings → Code security and analysis
2. 启用 "Secret scanning"
3. 启用 "Push protection"（阻止包含 secret 的推送）

## 最佳实践

1. **使用环境变量**：敏感信息通过环境变量注入，不写入代码
   ```bash
   export OPENROUTER_API_KEY="sk-or-v1-xxx"
   ```

2. **使用密钥管理服务**：
   - AWS Secrets Manager
   - HashiCorp Vault
   - Azure Key Vault

3. **配置文件模板化**：
   ```json
   // config.example.json
   {
     "api_key": "YOUR_API_KEY_HERE"
   }
   ```
   实际配置文件 `config.json` 加入 `.gitignore`

4. **Pre-commit Hook**：
   ```bash
   # .git/hooks/pre-commit
   #!/bin/bash
   gitleaks protect --staged --verbose
   ```

5. **定期审计**：每月检查一次仓库的 Security 标签页

## 紧急响应流程

如果 secret 已经被推送到 GitHub：

1. **立即撤销凭证**（5 分钟内）
2. **从 git 历史中移除**（使用 git filter-repo）
3. **强制推送覆盖远程历史**
4. **通知团队成员重新 clone 仓库**
5. **检查访问日志，确认影响范围**
6. **更新文档和 CI/CD 配置**