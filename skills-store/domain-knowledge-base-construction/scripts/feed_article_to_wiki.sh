#!/bin/bash
# Feed a WeChat article to the official-document-writing skill wiki
# Usage: ./feed_article_to_wiki.sh <article_url>

set -e

if [ -z "$1" ]; then
  echo "Usage: $0 <wechat_article_url>"
  exit 1
fi

ARTICLE_URL="$1"
SKILL_DIR="$HOME/.kiro/skills/official-document-writing"
WECHAT_READER="$HOME/.kiro/skills/wechat-reader/wechat_article_reader.py"

echo "📥 Extracting article from: $ARTICLE_URL"
python "$WECHAT_READER" "$ARTICLE_URL"

echo "✅ Article extracted successfully"
echo "📚 Article content ready for wiki evolution"
echo "💡 Next: Analyze content and update wiki files in $SKILL_DIR/wiki/"
