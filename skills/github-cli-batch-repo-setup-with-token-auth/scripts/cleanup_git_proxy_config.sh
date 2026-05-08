#!/bin/bash
# 清理 git 全局代理配置，解决 push 被重定向到只读代理的问题

set -e

echo "Checking git global config for proxy redirects..."

# 检查是否存在 gh-proxy 重定向配置
PROXY_CONFIG=$(git config --global --get url."https://gh-proxy.com/https://github.com".insteadOf 2>/dev/null || echo "")

if [ -n "$PROXY_CONFIG" ]; then
    echo "Found proxy redirect configuration:"
    echo "  url.https://gh-proxy.com/https://github.com.insteadOf = $PROXY_CONFIG"
    echo ""
    echo "This configuration redirects GitHub push operations to a read-only proxy."
    echo "Removing it..."
    
    git config --global --unset url."https://gh-proxy.com/https://github.com".insteadOf
    
    echo "✅ Proxy configuration removed successfully!"
    echo ""
    echo "You can now push to GitHub directly."
else
    echo "✅ No problematic proxy configuration found."
fi

echo ""
echo "Current git global config:"
git config --global --list | grep url || echo "No URL redirects configured."
