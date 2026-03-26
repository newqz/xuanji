# 玄机系统 SP-API 新增功能开发计划
## 版本: v0.4.0 规划
## 创建时间: 2026-03-03
## 来源: Amazon SP-API 官方文档学习

---

## 📊 开发进度

| API | 状态 | 完成时间 | 文件 |
|-----|------|---------|------|
| Data Kiosk API | ✅ 已完成 | 2026-03-03 | `adapters/amazon/data_kiosk_api.py` |
| Supply Sources API | ✅ 已完成 | 2026-03-03 | `adapters/amazon/supply_sources_api.py` |
| Tokens API | ✅ 已完成 | 2026-03-03 | `adapters/amazon/tokens_api.py` |
| Solicitations API | ✅ 已完成 | 2026-03-03 | `adapters/amazon/solicitations_api.py` |
| Uploads API | ✅ 已完成 | 2026-03-03 | `adapters/amazon/uploads_api.py` |

**当前进度**: 5/5 (100%)

**开发完成时间**: 2026-03-03

---

---

## 🎯 开发目标

基于 Amazon SP-API 官方文档学习，为玄机系统规划新增API功能，提升系统能力。

---

## 📋 开发计划概览

| 优先级 | API | 功能 | 预计工时 | 版本 |
|--------|-----|------|---------|------|
| P0 | Data Kiosk API | GraphQL销售数据查询 | 16h | v0.4.0 |
| P1 | Supply Sources API | 多地点库存管理 | 12h | v0.4.0 |
| P2 | Tokens API | 受限数据访问 | 8h | v0.4.1 |
| P2 | Solicitations API | 自动邀评 | 8h | v0.4.1 |
| P3 | Uploads API | 文件上传 | 6h | v0.5.0 |

---

## 🚀 P0 - Data Kiosk API (v0.4.0)

### 功能说明
使用 GraphQL 查询销售和流量数据，替代传统 Reports API。

### 为什么重要
1. **实时性**: 比Reports API更实时
2. **灵活性**: GraphQL自定义查询，只取需要的数据
3. **效率**: 减少API调用次数和数据传输量

### 技术实现

**新文件**: `adapters/amazon/data_kiosk_api.py`

```python
class DataKioskAPI:
    """Data Kiosk API - GraphQL销售数据查询"""
    
    async def create_query(self, graphql_query: str) -> Dict:
        """提交GraphQL查询"""
        pass
    
    async def get_query_status(self, query_id: str) -> Dict:
        """获取查询状态"""
        pass
    
    async def get_query_results(self, query_id: str) -> Dict:
        """获取查询结果"""
        pass
    
    async def get_sales_by_asin(self, asins: List[str], start_date: str, end_date: str) -> Dict:
        """查询ASIN销售数据"""
        query = """
        query {
          analytics_salesAndTrafficByAsin(
            startDate: "%s"
            endDate: "%s"
            asins: [%s]
            aggregateBy: CHILD
          ) {
            salesAndTrafficByAsin {
              asin
              sales {
                orderedProductSales {
                  amount
                }
                unitsOrdered
              }
              traffic {
                sessions
                pageViews
              }
            }
          }
        }
        """ % (start_date, end_date, ','.join(f'"{a}"' for a in asins))
        
        return await self.create_query(query)
    
    async def get_sales_by_date(self, start_date: str, end_date: str) -> Dict:
        """按日期查询销售数据"""
        pass
```

### API端点
```
POST /dataKiosk/2023-11-01/queries
GET  /dataKiosk/2023-11-01/queries/{queryId}
GET  /dataKiosk/2023-11-01/queries/{queryId}/results
```

### 开发任务
- [ ] 创建 `data_kiosk_api.py` 模块
- [ ] 实现 GraphQL 查询构建器
- [ ] 实现查询提交和结果获取
- [ ] 封装常用查询方法 (by ASIN, by Date)
- [ ] 添加错误处理
- [ ] 编写单元测试
- [ ] 更新 API 文档

### 工作量: 16小时

---

## 🏭 P1 - Supply Sources API (v0.4.0)

### 功能说明
多地点库存管理 (Multi-Location Inventory, MLI)。

### 为什么重要
1. **多仓库支持**: 管理多个库存地点
2. **配送优化**: 优化配送速度和成本
3. **库存分配**: 智能分配库存到不同地点

### 技术实现

**新文件**: `adapters/amazon/supply_sources_api.py`

```python
class SupplySourcesAPI:
    """Supply Sources API - 多地点库存管理"""
    
    async def create_supply_source(self, source_data: Dict) -> Dict:
        """创建供应源"""
        pass
    
    async def update_supply_source(self, supply_source_id: str, source_data: Dict) -> Dict:
        """更新供应源"""
        pass
    
    async def get_supply_source(self, supply_source_id: str) -> Dict:
        """获取供应源详情"""
        pass
    
    async def list_supply_sources(self) -> List[Dict]:
        """列出所有供应源"""
        pass
    
    async def update_inventory_by_location(self, sku: str, supply_source_id: str, quantity: int) -> Dict:
        """更新特定地点的库存"""
        pass
```

### API端点
```
POST   /supplySources/2020-07-01/supplySources
PUT    /supplySources/2020-07-01/supplySources/{supplySourceId}
GET    /supplySources/2020-07-01/supplySources/{supplySourceId}
GET    /supplySources/2020-07-01/supplySources
DELETE /supplySources/2020-07-01/supplySources/{supplySourceId}
```

### 开发任务
- [ ] 创建 `supply_sources_api.py` 模块
- [ ] 实现 CRUD 操作
- [ ] 实现库存更新功能
- [ ] 集成到现有 FBA Inventory 流程
- [ ] 添加错误处理
- [ ] 编写单元测试
- [ ] 更新 API 文档

### 工作量: 12小时

---

## 🔐 P2 - Tokens API (v0.4.1)

### 功能说明
获取受限数据令牌 (Restricted Data Token, RDT)，用于访问PII数据。

### 为什么重要
1. **访问PII**: 获取买家地址、电话等敏感信息
2. **合规性**: 符合Amazon安全要求
3. **订单履约**: 需要PII进行配送

### 技术实现

**修改文件**: `adapters/amazon/sp_api.py`

```python
async def get_restricted_data_token(self, paths: List[str]) -> str:
    """
    获取受限数据令牌 (RDT)
    
    Args:
        paths: 需要访问的受限资源路径
        
    Returns:
        RDT Token
    """
    response = await self._make_request(
        "POST",
        f"{self.base_url}/tokens/2021-03-01/restrictedDataToken",
        json_data={"restrictedResources": [{"method": "GET", "path": p} for p in paths]}
    )
    return response.json().get("restrictedDataToken")

async def get_order_with_pii(self, order_id: str) -> Order:
    """获取包含PII的订单详情"""
    # 1. 获取 RDT
    rdt = await self.get_restricted_data_token([f"/orders/v0/orders/{order_id}"])
    
    # 2. 使用 RDT 请求订单
    # ... 实现代码
```

### API端点
```
POST /tokens/2021-03-01/restrictedDataToken
```

### 开发任务
- [ ] 实现 `get_restricted_data_token()` 方法
- [ ] 修改订单获取方法支持PII
- [ ] 添加错误处理
- [ ] 编写单元测试

### 工作量: 8小时

---

## 📧 P2 - Solicitations API (v0.4.1)

### 功能说明
向买家发送非关键性请求，如邀评邮件。

### 为什么重要
1. **自动邀评**: 自动请求产品评价
2. **提升评价**: 增加产品评论数量
3. **卖家反馈**: 请求卖家反馈

### 技术实现

**新文件**: `adapters/amazon/solicitations_api.py`

```python
class SolicitationsAPI:
    """Solicitations API - 买家沟通"""
    
    async def get_solicitation_actions_for_order(self, amazon_order_id: str) -> List[Dict]:
        """获取订单可用的邀评动作"""
        pass
    
    async def send_product_review_solicitation(self, amazon_order_id: str) -> Dict:
        """发送产品评价邀请"""
        pass
    
    async def send_seller_feedback_solicitation(self, amazon_order_id: str) -> Dict:
        """发送卖家反馈邀请"""
        pass
```

### API端点
```
GET  /solicitations/v1/orders/{amazonOrderId}
POST /solicitations/v1/orders/{amazonOrderId}/solicitations/productReviewAndSellerFeedback
```

### 开发任务
- [ ] 创建 `solicitations_api.py` 模块
- [ ] 实现邀评功能
- [ ] 添加自动邀评策略
- [ ] 编写单元测试

### 工作量: 8小时

---

## 📤 P3 - Uploads API (v0.5.0)

### 功能说明
上传文件到Amazon，如产品图片。

### 技术实现

```python
class UploadsAPI:
    """Uploads API - 文件上传"""
    
    async def create_upload_destination(self, resource: str, content_type: str) -> Dict:
        """创建上传目标"""
        pass
    
    async def upload_file(self, file_path: str, resource: str) -> Dict:
        """上传文件"""
        pass
```

### 工作量: 6小时

---

## 📅 开发时间表

```
v0.4.0 (2026-03-15)
├── Data Kiosk API     [16h] 3月3日-3月7日
├── Supply Sources API [12h] 3月8日-3月11日
└── 测试 & 文档        [8h]  3月12日-3月13日

v0.4.1 (2026-03-30)
├── Tokens API         [8h]  3月14日-3月17日
├── Solicitations API  [8h]  3月18日-3月21日
└── 测试 & 文档        [4h]  3月22日-3月23日

v0.5.0 (2026-04-15)
├── Uploads API        [6h]  4月1日-4月3日
└── 其他优化           [10h] 4月4日-4月10日
```

---

## 💰 成本估算

| 项目 | 工时 | 单价 | 成本 |
|------|------|------|------|
| Data Kiosk API | 16h | $50/h | $800 |
| Supply Sources API | 12h | $50/h | $600 |
| Tokens API | 8h | $50/h | $400 |
| Solicitations API | 8h | $50/h | $400 |
| 测试 & 文档 | 12h | $40/h | $480 |
| **总计** | **56h** | - | **$2,680** |

---

## 📊 预期收益

1. **Data Kiosk API**: 实时销售数据分析，提升决策效率
2. **Supply Sources API**: 支持多仓库客户，扩大用户群
3. **Tokens API**: 支持订单履约，提升用户体验
4. **Solicitations API**: 自动邀评，提升卖家评价数

---

## ✅ 验收标准

- [ ] 所有新API通过单元测试
- [ ] 集成测试通过
- [ ] 文档更新完成
- [ ] 代码审查通过
- [ ] 性能测试通过

---

*本计划基于 Amazon SP-API 官方文档制定*
*制定者: 千影 (Qianying)*
*日期: 2026-03-03*
