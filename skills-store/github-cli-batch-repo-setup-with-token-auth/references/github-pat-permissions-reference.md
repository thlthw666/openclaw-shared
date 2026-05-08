# GitHub Personal Access Token 权限参考

## Token 类型与权限差异

### Classic Token (ghp_ 前缀)

**完整仓库访问需要的权限：**
- `repo` - 完整仓库控制权限
  - 包含：创建仓库、推送代码、管理分支、删除仓库
  - 必需场景：`gh repo create`、`git push`、分支保护设置

**只读 Token 的限制：**
- `public_repo` - 仅公开仓库访问
  - 可以：查看公开仓库、clone 公开代码
  - 不能：创建仓库、推送代码、修改设置

### Fine-grained Token (github_pat_ 前缀)

**权限粒度更细：**
- Repository permissions → Contents → Read and write
- Repository permissions → Administration → Read and write（创建仓库需要）
- Account permissions → 根据需要选择

**常见错误信息：**
```
Resource not accessible by personal access token
```
原因：Token 缺少 `repo` 或对应的 fine-grained 权限

## Token 生成步骤

1. GitHub → Settings → Developer settings → Personal access tokens
2. 选择 "Tokens (classic)" 或 "Fine-grained tokens"
3. Classic Token：勾选 `repo` 完整权限
4. Fine-grained Token：选择 Repository access + Contents write + Administration write
5. 设置过期时间（建议 90 天，定期轮换）
6. 生成后立即保存（只显示一次）

## Token 验证方法

```bash
# 验证 token 有效性和权限范围
gh auth status

# 输出示例（有 repo 权限）：
# ✓ Logged in to github.com account thlthw666 (/root/.config/gh/hosts.yml)
# ✓ Git operations protocol: https
# ✓ Token: ghp_****
# ✓ Token scopes: 'repo', 'workflow'

# 输出示例（只读权限）：
# ✓ Token scopes: 'public_repo'  ← 只能读取公开仓库
```

## 安全最佳实践

1. **最小权限原则**：只授予任务所需的最小权限
2. **定期轮换**：建议 90 天更换一次 token
3. **IP 限制**：Fine-grained token 支持 IP 白名单
4. **审计日志**：定期检查 Settings → Security log 查看 token 使用记录
5. **泄露响应**：发现泄露立即在 Settings → Personal access tokens 撤销

## 权限不足排查清单

- [ ] Token 是否包含 `repo` scope（classic）或 Contents write（fine-grained）
- [ ] Token 是否已过期
- [ ] Token 是否被撤销
- [ ] 仓库是否在 token 的访问范围内（fine-grained token 需要指定仓库）
- [ ] 组织仓库是否需要额外的 SSO 授权