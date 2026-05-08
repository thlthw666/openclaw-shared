# Git 全局配置与代理冲突排查

## 问题现象

### 症状 1：git push 连接挂死

```bash
$ git push origin master
Enumerating objects: 100, done.
Counting objects: 100% (100/100), done.
Delta compression using up to 8 threads
Compressing objects: 100% (80/80), done.
Writing objects:   5% (5/100), 1.2 MiB | 512 KiB/s
# 卡在这里，无响应，最终超时
```

### 症状 2：TLS 握手成功但数据传输失败

```bash
$ GIT_TRACE=1 GIT_CURL_VERBOSE=1 git push origin master
* Connected to gh-proxy.com (1.2.3.4) port 443
* TLSv1.3 (OUT), TLS handshake, Client hello (1):
* TLSv1.3 (IN), TLS handshake, Server hello (2):
* SSL connection using TLSv1.3 / TLS_AES_128_GCM_SHA256
# 握手成功，但后续无数据传输
```

### 症状 3：git fetch 正常，git push 失败

```bash
$ git fetch origin  # ✅ 成功
$ git push origin master  # ❌ 超时或挂死
```

## 根本原因

git 全局配置将 GitHub 流量重定向到只读代理（如 gh-proxy、ghproxy.com），这些代理只支持 `git fetch`/`git clone`，不支持 `git push`。

### 检查方法

```bash
# 查看全局配置
git config --global --list | grep url

# 常见问题配置：
url.https://gh-proxy.com/https://github.com.insteadof=https://github.com
url.https://ghproxy.com/https://github.com.insteadof=https://github.com
url.https://mirror.ghproxy.com/https://github.com.insteadof=https://github.com
```

### 配置来源

这些配置通常来自：
1. 加速 clone 的脚本或工具自动添加
2. 网络环境配置（如公司内网、教育网）
3. 某些 Git GUI 工具的默认设置

## 解决方案

### 方案 1：移除全局代理配置（推荐）

```bash
# 移除 gh-proxy 重定向
git config --global --unset url."https://gh-proxy.com/https://github.com".insteadOf

# 移除 ghproxy 重定向
git config --global --unset url."https://ghproxy.com/https://github.com".insteadOf

# 验证配置已移除
git config --global --list | grep url
```

### 方案 2：仅对特定仓库禁用代理

```bash
cd /path/to/repo

# 仓库级配置覆盖全局配置
git config --local url."https://github.com".insteadOf "https://gh-proxy.com/https://github.com"
```

### 方案 3：使用 SSH 协议（绕过 HTTPS 代理）

```bash
# 修改 remote URL 为 SSH
git remote set-url origin git@github.com:username/repo.git

# 推送（需要配置 SSH key）
git push origin master
```

### 方案 4：临时禁用配置

```bash
# 单次推送时禁用全局配置
git -c url."https://github.com".insteadOf="" push origin master
```

## 代理配置最佳实践

### 1. 区分读写场景

**只读操作（fetch/clone）使用代理：**
```bash
# 不要用 insteadOf，改用 HTTP 代理
git config --global http.proxy http://proxy.example.com:8080
git config --global https.proxy http://proxy.example.com:8080
```

**写操作（push）直连：**
```bash
# 对 GitHub 禁用代理
git config --global http.https://github.com.proxy ""
```

### 2. 使用条件配置

在 `~/.gitconfig` 中：
```ini
[includeIf "gitdir:~/work/"]
    path = ~/.gitconfig-work

[includeIf "gitdir:~/personal/"]
    path = ~/.gitconfig-personal
```

`~/.gitconfig-work`（公司项目，使用代理）：
```ini
[http]
    proxy = http://corporate-proxy:8080
```

`~/.gitconfig-personal`（个人项目，直连）：
```ini
[http]
    proxy = ""
```

### 3. 环境变量控制

```bash
# 临时启用代理（仅当前 shell）
export http_proxy=http://proxy.example.com:8080
export https_proxy=http://proxy.example.com:8080

# 临时禁用代理
unset http_proxy https_proxy
```

## 诊断工具

### 1. 追踪 git 网络请求

```bash
# 详细日志
GIT_TRACE=1 GIT_CURL_VERBOSE=1 git push origin master 2>&1 | tee git-push.log

# 关键信息：
# - 实际连接的 URL（是否被重定向）
# - TLS 握手状态
# - HTTP 请求头和响应
```

### 2. 测试代理可达性

```bash
# 测试代理是否支持 git-receive-pack（push 操作）
curl -v https://gh-proxy.com/https://github.com/username/repo.git/info/refs?service=git-receive-pack

# 如果返回 403 或 404，说明代理不支持 push
```

### 3. 对比直连和代理

```bash
# 直连 GitHub
time git ls-remote https://github.com/username/repo.git

# 通过代理
time git ls-remote https://gh-proxy.com/https://github.com/username/repo.git
```

## 常见代理服务限制

| 代理服务 | 支持 clone/fetch | 支持 push | 备注 |
|---------|-----------------|-----------|------|
| gh-proxy.com | ✅ | ❌ | 只读镜像 |
| ghproxy.com | ✅ | ❌ | 只读镜像 |
| fastgit.org | ✅ | ❌ | 只读镜像 |
| gitclone.com | ✅ | ❌ | 只读镜像 |
| GitHub 官方 | ✅ | ✅ | 完整功能 |

## 排查清单

遇到 git push 问题时，按顺序检查：

- [ ] `git config --global --list | grep url` 是否有 insteadOf 配置
- [ ] `git config --global --list | grep proxy` 是否有代理配置
- [ ] `git remote -v` 确认 remote URL 是否正确
- [ ] `curl -I https://github.com` 测试直连 GitHub 是否正常
- [ ] `GIT_TRACE=1 git push` 查看详细日志
- [ ] 尝试 SSH 协议：`git remote set-url origin git@github.com:user/repo.git`
- [ ] 检查防火墙/网络策略是否阻断 git-receive-pack

## 预防措施

1. **不要盲目使用加速脚本**：很多「GitHub 加速」脚本会修改全局配置
2. **定期审查 git 配置**：`git config --global --list` 检查异常配置
3. **使用 SSH 协议**：避免 HTTPS 代理问题
4. **文档化团队配置**：在项目 README 中说明推荐的 git 配置