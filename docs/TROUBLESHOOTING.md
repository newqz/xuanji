# 玄机系统故障排查指南
## 版本: v0.3.1
## 最后更新: 2026-03-03

---

## 🚨 快速诊断

### 健康检查命令

```bash
# 1. 检查服务状态
curl http://localhost:8000/health

# 2. 检查Amazon连接 (需要配置凭证)
python3 -c "
import asyncio
from xuanji.adapters.amazon.sp_api import AmazonSPAPI

async def test():
    client = AmazonSPAPI(use_sandbox=True)
    try:
        orders = await client.get_orders(max_results=1)
        print('✅ Amazon连接正常')
    except Exception as e:
        print(f'❌ 连接失败: {e}')

asyncio.run(test())
"
```

---

## 🔴 严重错误

### 1. 启动失败

#### 症状
```
ImportError: No module named 'xuanji'
```

#### 原因
- 未正确设置 Python 路径
- 依赖未安装

#### 解决
```bash
# 1. 进入项目目录
cd /root/.openclaw/workspace/xuanji

# 2. 安装依赖
pip3 install -r requirements.txt

# 3. 设置 PYTHONPATH
export PYTHONPATH=/root/.openclaw/workspace:$PYTHONPATH

# 4. 验证
python3 -c "from xuanji.adapters.amazon.sp_api import AmazonSPAPI; print('✅ 导入成功')"
```

---

### 2. 认证失败 (401 Unauthorized)

#### 症状
```
HTTPStatusError: 401 Unauthorized
```

#### 原因分析
1. Refresh Token 过期
2. Client ID/Secret 错误
3. 应用未授权该市场

#### 排查步骤

**步骤 1: 检查凭证配置**
```bash
echo $AMAZON_CLIENT_ID
echo $AMAZON_CLIENT_SECRET
echo $AMAZON_REFRESH_TOKEN
```

**步骤 2: 验证凭证有效性**
```python
import asyncio
import httpx

async def test_auth():
    client_id = "your-client-id"
    client_secret = "your-client-secret"
    refresh_token = "your-refresh-token"
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.amazon.com/auth/o2/token",
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "client_id": client_id,
                "client_secret": client_secret,
            },
        )
        
        if response.status_code == 200:
            print("✅ 凭证有效")
            data = response.json()
            print(f"Token类型: {data.get('token_type')}")
            print(f"过期时间: {data.get('expires_in')}秒")
        else:
            print(f"❌ 凭证无效: {response.text}")

asyncio.run(test_auth())
```

**步骤 3: 重新授权 (如果凭证无效)**
1. 登录 [Seller Central](https://sellercentral.amazon.com)
2. 进入 **Partner Network** > **Develop Apps**
3. 找到您的应用，点击 **Authorize**
4. 选择市场，点击 **Generate refresh token**
5. 更新 `.env` 文件

---

### 3. 权限不足 (403 Forbidden)

#### 症状
```
{
  "errors": [{
    "message": "Access to requested resource is denied.",
    "code": "Unauthorized"
  }]
}
```

#### 原因
- 卖家账户没有权限访问该数据
- 应用未获得相应权限

#### 解决
1. 确认 Seller Central 账户有权限查看该数据
2. 检查应用权限设置
3. 确认授权时选择了正确的市场

---

## 🟡 常见警告

### 1. 限流警告 (429 Too Many Requests)

#### 症状
```
HTTPStatusError: 429 Too Many Requests
x-amzn-RateLimit-Limit: 0.5
x-amzn-RateLimit-Remaining: 0
```

#### 说明
- 系统会自动重试 (指数退避)
- 无需手动干预
- 如频繁触发，考虑：
  - 减少请求频率
  - 升级到 SP-API Advanced Tier
  - 检查是否有其他应用同时使用 API

#### 监控限流状态
```python
import asyncio
from xuanji.adapters.amazon.sp_api import AmazonSPAPI

async def check_rate_limit():
    client = AmazonSPAPI()
    
    # 触发一次请求
    await client.get_orders(max_results=1)
    
    # 查看限流信息
    print(f"限流: {client.rate_limiter.get_limit('orders')} req/s")
    print(f"剩余: {client.rate_limiter.get_remaining('orders')}")

asyncio.run(check_rate_limit())
```

---

### 2. Token 刷新频繁

#### 症状
日志中频繁出现 Token 刷新记录

#### 原因
- Access Token 有效期1小时，这是正常行为
- 但如果在短时间内多次刷新，可能是并发问题

#### 解决
- 确保使用玄机系统 v0.3.1+ (已修复并发安全问题)
- 检查是否有多个实例同时运行

---

## 🟢 性能问题

### 1. API 响应慢

#### 排查
```python
import time
import asyncio
from xuanji.adapters.amazon.sp_api import AmazonSPAPI

async def benchmark():
    client = AmazonSPAPI()
    
    start = time.time()
    orders = await client.get_orders(max_results=10)
    elapsed = time.time() - start
    
    print(f"请求10个订单耗时: {elapsed:.2f}秒")
    print(f"平均每个订单: {elapsed/10:.2f}秒")

asyncio.run(benchmark())
```

#### 优化建议
- 使用 `max_results` 限制返回数量
- 避免频繁调用 (使用缓存)
- 批量操作使用 Feeds API

---

### 2. 内存占用高

#### 原因
- 大量数据缓存在内存
- 未及时释放的 HTTP 客户端

#### 解决
- 定期重启服务
- 监控内存使用
- 使用流式处理大报告

---

## 📋 配置问题

### 1. 环境变量未生效

#### 检查
```bash
# 检查变量是否存在
env | grep AMAZON

# 检查 .env 文件位置
ls -la /root/.openclaw/workspace/xuanji/.env

# 重新加载
cd /root/.openclaw/workspace/xuanji
source .env
```

### 2. 配置文件格式错误

#### 正确格式 (.env)
```bash
# ✅ 正确
AMAZON_CLIENT_ID=amzn1.application-oa2-client.xxxxxx
AMAZON_CLIENT_SECRET=xxxxxxxxxx
AMAZON_REFRESH_TOKEN=Atzr|xxxxxxxxxx

# ❌ 错误 (有空格或引号)
AMAZON_CLIENT_ID="amzn1.application-oa2-client.xxxxxx"
AMAZON_CLIENT_ID = amzn1.application-oa2-client.xxxxxx
```

---

## 🔧 调试模式

### 开启详细日志

```python
import logging
import asyncio
from xuanji.adapters.amazon.sp_api import AmazonSPAPI

# 开启调试日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

async def debug():
    client = AmazonSPAPI(use_sandbox=True)
    orders = await client.get_orders(max_results=1)
    print(f"获取到 {len(orders)} 个订单")

asyncio.run(debug())
```

---

## 📞 获取帮助

### 自查清单
- [ ] 凭证是否正确配置？
- [ ] 应用是否已授权？
- [ ] 网络连接是否正常？
- [ ] 使用的是最新代码？
- [ ] 查看 [自授权配置指南](SELF_AUTHORIZATION.md)
- [ ] 查看 [API使用示例](API_EXAMPLES.md)

### 日志位置
```bash
# 应用日志
tail -f /var/log/xuanji/app.log

# 错误日志
tail -f /var/log/xuanji/error.log
```

---

## 📝 错误代码速查

| HTTP状态码 | 含义 | 常见原因 | 解决 |
|-----------|------|---------|------|
| 200 | 成功 | - | - |
| 400 | 请求参数错误 | 缺少必需参数 | 检查参数 |
| 401 | 未授权 | Token过期/无效 | 重新授权 |
| 403 | 禁止访问 | 权限不足 | 检查权限 |
| 404 | 未找到 | 资源不存在 | 检查ID |
| 429 | 限流 | 请求太频繁 | 等待重试 |
| 500 | 服务器错误 | Amazon内部错误 | 稍后重试 |
| 503 | 服务不可用 | Amazon维护 | 稍后重试 |

---

*最后更新: 2026-03-03*
*维护者: 千影 (Qianying)*
