# 飞书多维表格 API 参考文档

## API 基础信息

**Base URL**: `https://open.feishu.cn/open-apis/bitable/v1`

**认证方式**: Bearer Token (tenant_access_token)

---

## 获取 tenant_access_token

```python
def get_tenant_access_token(app_id, app_secret):
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": app_id,
        "app_secret": app_secret
    }
    response = requests.post(url, json=payload)
    return response.json()["tenant_access_token"]
```

---

## 表格结构操作

### 获取表格字段列表

```python
GET /apps/{app_id}/tables/{table_id}/fields

headers = {"Authorization": f"Bearer {token}"}
```

**响应示例**:
```json
{
  "data": {
    "items": [
      {
        "field_id": "fldXXX",
        "field_name": "股票名称",
        "type": 1
      }
    ]
  }
}
```

### 创建字段

```python
POST /apps/{app_id}/tables/{table_id}/fields

payload = {
    "field_name": "当前价格",
    "type": 2  # 1=文本, 2=数字, 3=单选, 7=复选框, 11=人员, 13=电话, 15=超链接
}
```

**字段类型对照表**:

| type | 字段类型 | 说明 |
|------|----------|------|
| 1 | 文本 | 单行文本 |
| 2 | 数字 | 数值 |
| 3 | 单选 | 需要配置options |
| 4 | 多选 | 需要配置options |
| 5 | 日期 | 日期格式 |
| 7 | 复选框 | 布尔值 |
| 11 | 人员 | 飞书用户 |
| 13 | 电话 | 电话号码 |
| 15 | 超链接 | URL |
| 17 | 附件 | 文件 |
| 20 | 公式 | **无法通过API创建** |
| 21 | 双向关联 | 关联其他表 |

**⚠️ 重要限制**: 公式字段（type=20）无法通过API创建，必须在飞书界面手动配置。

---

## 视图操作

### 创建视图

```python
POST /apps/{app_id}/tables/{table_id}/views

payload = {
    "view_name": "📊 持仓追踪",
    "view_type": "grid"  # grid=表格视图, kanban=看板, gallery=画册, gantt=甘特图
}
```

### 获取视图列表

```python
GET /apps/{app_id}/tables/{table_id}/views
```

---

## 记录操作

### 获取记录列表

```python
GET /apps/{app_id}/tables/{table_id}/records

params = {
    "page_size": 100,
    "page_token": "xxx"  # 分页token
}
```

**响应示例**:
```json
{
  "data": {
    "items": [
      {
        "record_id": "recXXX",
        "fields": {
          "股票名称": "腾讯控股",
          "股票代码": "00700",
          "买入价格": 320.5
        }
      }
    ],
    "has_more": false
  }
}
```

### 更新记录

```python
PUT /apps/{app_id}/tables/{table_id}/records/{record_id}

payload = {
    "fields": {
        "当前价格": 350.2,
        "持仓天数": 45
    }
}
```

### 批量更新记录

```python
POST /apps/{app_id}/tables/{table_id}/records/batch_update

payload = {
    "records": [
        {
            "record_id": "recXXX",
            "fields": {"当前价格": 350.2}
        },
        {
            "record_id": "recYYY",
            "fields": {"当前价格": 120.5}
        }
    ]
}
```

---

## 权限管理

### 机器人权限配置

**必需权限**:
- `bitable:app` - 访问多维表格应用
- `bitable:app:readonly` - 读取表格数据
- `bitable:app:write` - 编辑表格数据

**授权步骤**:
1. 打开飞书多维表格
2. 点击右上角「分享」或「···」
3. 搜索机器人应用ID
4. 授予「可编辑」权限

**常见错误**:
- `403 Forbidden` - 机器人未被授予表格编辑权限
- `99991663` - 无权限操作该资源

---

## 错误码参考

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 99991663 | 无权限操作 | 检查机器人是否被授予表格编辑权限 |
| 99991400 | 参数错误 | 检查请求参数格式 |
| 99991401 | token无效 | 重新获取tenant_access_token |
| 99991668 | 资源不存在 | 检查app_id/table_id/record_id是否正确 |

---

## 最佳实践

1. **批量操作优先**: 使用batch_update而非逐条更新，减少API调用次数
2. **错误重试**: 网络错误时实现指数退避重试
3. **Token缓存**: tenant_access_token有效期2小时，应缓存复用
4. **分页处理**: 记录数超过100时需要处理分页
5. **字段映射**: 使用field_id而非field_name更稳定
