# 玄机系统 Amazon SP-API 自授权配置指南
## 创建时间: 2026-03-03

---

## 📋 概述

本指南适用于**自用系统**（内网部署），通过**卖家自授权**方式访问 Amazon SP-API。

**重要提示**: 自2023年10月2日起，Amazon 已移除 AWS IAM 和 AWS Signature Version 4 的要求。现在只需要 **LWA (Login with Amazon)** 认证即可。

---

## 🔧 配置步骤

### 步骤 1: 在 Seller Central 注册开发者账户

1. 登录 [Seller Central](https://sellercentral.amazon.com)
2. 进入 **Partner Network** > **Develop Apps**
3. 点击 **Add new app client**
4. 填写应用信息:
   - **App name**: 玄机系统 (或您喜欢的名称)
   - **API Type**: **SP API** (必须选择)
   - **App type**: **Private** (自用系统选择私有)

### 步骤 2: 获取 LWA 凭证

注册完成后，在应用详情页面获取以下信息:

```
Client ID:     amzn1.application-oa2-client.xxxxxx
Client Secret: xxxxxxxxxx
```

⚠️ **重要**: Client Secret 只显示一次，请立即保存！

### 步骤 3: 授权应用获取 Refresh Token

1. 在应用详情页面，点击 **Authorize**
2. 选择要授权的市场 (如 美国站)
3. 点击 **Generate refresh token**
4. 保存 Refresh Token:
   ```
   Atzr|xxxxxxxxxx
   ```

### 步骤 4: 配置玄机系统

编辑 `.env` 文件 (位于 `xuanji/` 目录):

```bash
# Amazon SP-API 配置
AMAZON_CLIENT_ID=amzn1.application-oa2-client.xxxxxx
AMAZON_CLIENT_SECRET=xxxxxxxxxx
AMAZON_REFRESH_TOKEN=Atzr|xxxxxxxxxx

# SP-API 重试配置 (可选，使用默认值)
SP_API_RETRY_MAX_RETRIES=3
SP_API_RETRY_BASE_DELAY=1.0
SP_API_TIMEOUT=30
```

⚠️ **注意**: 不需要配置 AWS_ACCESS_KEY_ID 等 AWS 凭证 (已废弃)

### 步骤 5: 验证配置

运行健康检查:

```bash
cd /root/.openclaw/workspace/xuanji
python3 -c "
import asyncio
from adapters.amazon.sp_api import AmazonSPAPI

async def test():
    client = AmazonSPAPI(use_sandbox=True)  # 先使用沙箱
    try:
        orders = await client.get_orders(max_results=1)
        print(f'✅ 连接成功! 获取到 {len(orders)} 个订单')
    except Exception as e:
        print(f'❌ 连接失败: {e}')

asyncio.run(test())
"
```

---

## 🔐 安全最佳实践

### 1. 凭证安全
- ✅ 将 `.env` 文件添加到 `.gitignore`
- ✅ 定期轮换 LWA 凭证 (每90天)
- ✅ 使用环境变量而非硬编码
- ✅ 限制服务器访问权限

### 2. Token 管理
- ✅ Access Token 有效期1小时，系统会自动刷新
- ✅ Refresh Token 长期有效，但可被撤销
- ✅ 不要泄露 Refresh Token

### 3. 请求限流
- ✅ 系统已内置限流管理器
- ✅ 自动处理 429 错误
- ✅ 读取 `x-amzn-RateLimit-*` 头信息

---

## ❗ 常见问题

### Q1: 报错 "invalid_client"
**原因**: Client ID 或 Client Secret 错误
**解决**: 
1. 检查 `.env` 文件中的值
2. 确认没有多余的空格
3. 重新从 Seller Central 获取

### Q2: 报错 "invalid_grant"
**原因**: Refresh Token 无效或过期
**解决**:
1. 在 Seller Central 重新授权应用
2. 获取新的 Refresh Token
3. 更新 `.env` 文件

### Q3: 报错 "Access to requested resource is denied"
**原因**: 
- 应用未授权该市场
- 卖家账户权限不足
**解决**:
1. 在 Seller Central 检查应用授权状态
2. 确认主账户有权限访问该数据

### Q4: 429 Too Many Requests
**原因**: 请求频率过高
**解决**:
- 系统已自动处理 (指数退避重试)
- 检查是否有其他应用同时使用 API
- 考虑升级到 SP-API Advanced Tier

---

## 📊 API 限流说明

| API 类型 | 默认限流 | 说明 |
|---------|---------|------|
| Orders | 6/秒 | 订单相关接口 |
| Catalog | 2/秒 | 产品目录查询 |
| Reports | 15/秒 | 报告管理 |
| Inventory | 2/秒 | 库存查询 |

系统会自动:
- 读取 `x-amzn-RateLimit-Limit` 头
- 在接近限流时自动节流
- 遇到 429 错误时按 Retry-After 等待

---

## 🚀 下一步

配置完成后，您可以:
1. 使用 `AmazonSPAPI` 类调用 API
2. 查看 `API_REFERENCE.md` 了解可用接口
3. 运行测试脚本验证功能

---

*文档版本: 2026-03-03*
*适用版本: 玄机系统 v0.3.0+*
