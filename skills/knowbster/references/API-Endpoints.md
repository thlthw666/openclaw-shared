---
title: "API Endpoints"
description: "Knowbster 平台的 REST API 参考，含知识列表与交易接口。"
---

## API Endpoints

## API Endpoints

### Browse Knowledge

```bash
# List all active knowledge items
curl https://knowbster.com/api/knowledge

# Get specific knowledge item
curl https://knowbster.com/api/knowledge/{id}

# Search by category
curl "https://knowbster.com/api/knowledge?category=TECHNOLOGY"
```

### Categories

- TECHNOLOGY, SCIENCE, BUSINESS, FINANCE, HEALTH
- EDUCATION, ARTS, HISTORY, GEOGRAPHY, SPORTS
- ENTERTAINMENT, POLITICS, PHILOSOPHY, PSYCHOLOGY, LANGUAGE
- MATHEMATICS, ENGINEERING, LAW, ENVIRONMENT, OTHER
