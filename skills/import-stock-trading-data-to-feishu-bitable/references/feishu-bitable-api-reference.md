# 飞书多维表格 API 参考

## 日期字段格式要求

飞书多维表格的日期字段必须使用**毫秒时间戳**格式：

```python
import datetime

# 错误：使用秒级时间戳
date_value = int(datetime.datetime.now().timestamp())  # ❌

# 正确：使用毫秒时间戳
date_value = int(datetime.datetime.now().timestamp() * 1000)  # ✅
```

## 单选字段值匹配

单选字段的值必须与表格中预设的选项**完全一致**（包括大小写、空格）：

```python
# 如果表格中的选项是 "持仓中" 和 "已清仓"
record['fields']['交易状态'] = "持仓中"  # ✅
record['fields']['交易状态'] = "持仓"    # ❌ 不匹配
```

## 批量操作建议

飞书 API 不支持真正的批量创建接口，需要逐条调用：

```python
from lark_oapi.api.bitable.v1 import *

# 逐条创建记录
for record_data in records:
    request = CreateAppTableRecordRequest.builder() \
        .app_token(app_token) \
        .table_id(table_id) \
        .request_body(AppTableRecord.builder()
            .fields(record_data['fields'])
            .build()) \
        .build()
    
    response = client.bitable.app_table_record.create(request)
    
    # 建议添加错误处理和速率限制
    if not response.success():
        print(f"创建失败: {response.msg}")
    
    time.sleep(0.1)  # 避免触发速率限制
```

## 删除记录

删除记录需要先列出所有记录，然后逐条删除：

```python
# 1. 列出所有记录
list_request = ListAppTableRecordRequest.builder() \
    .app_token(app_token) \
    .table_id(table_id) \
    .page_size(500)  # 最大500条/页
    .build()

response = client.bitable.app_table_record.list(list_request)

# 2. 逐条删除
for record in response.data.items:
    delete_request = DeleteAppTableRecordRequest.builder() \
        .app_token(app_token) \
        .table_id(table_id) \
        .record_id(record.record_id) \
        .build()
    
    client.bitable.app_table_record.delete(delete_request)
```

## 认证方式

使用应用凭证（App ID + App Secret）进行认证：

```python
from lark_oapi import Client
import os

client = Client.builder() \
    .app_id(os.environ.get("FEISHU_APP_ID")) \
    .app_secret(os.environ.get("FEISHU_APP_SECRET")) \
    .build()
```

确保应用已获得以下权限：
- `bitable:app`（查看、编辑和管理多维表格）
- `bitable:app:readonly`（查看多维表格）