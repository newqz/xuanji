# 玄机系统 Amazon SP-API 改进任务清单
## 创建时间: 2026-03-03
## 更新: 2026-03-03 (修正 AWS SigV4 误解)

---

## 📢 重要说明

### 2023年10月2日重大变更
Amazon 已**移除** AWS IAM 和 AWS Signature Version 4 的要求！
- 官方公告: https://developer-docs.amazon.com/sp-api/changelog/sp-api-will-no-longer-require-aws-iam-or-aws-signature-version-4
- **现在只需要 LWA Access Token**

### 玄机系统状态
**当前实现实际上是正确的！**
- `_get_headers()` 只返回 LWA Token ✅
- 不需要 AWS 凭证 ✅
- 适合内网部署的自授权系统 ✅

**需要做的**:
1. 清理历史遗留的 `sign_request` 函数
2. 移除 AWS 凭证配置
3. 添加错误处理和重试机制

---

## 🟠 P1 - 重要改进

### 1. 清理历史遗留代码
**文件**: `xuanji/adapters/amazon/sp_api.py`

**清理内容**:
- [ ] 移除未使用的 `sign_request()` 函数 (~80行)
- [ ] 移除 `AWS_ACCESS_KEY_ID` 配置引用
- [ ] 移除 `AWS_SECRET_ACCESS_KEY` 配置引用
- [ ] 移除 `AWS_REGION` 配置引用（如果仅用于签名）
- [ ] 更新注释，说明 2023年10月后的简化认证

**工作量**: 2小时

---

### 2. 添加完整错误处理和重试机制
**文件**: `xuanji/adapters/amazon/sp_api.py`
**问题**: 仅使用 `response.raise_for_status()`，缺少特定错误处理

**实现方案**:
```python
import asyncio
from functools import wraps
from httpx import HTTPStatusError

def retry_with_backoff(max_retries=3, base_delay=1):
    """指数退避重试装饰器"""
    def decorator(func):
        @wraps(func)
        async def wrapper(self, *args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return await func(self, *args, **kwargs)
                except HTTPStatusError as e:
                    status_code = e.response.status_code
                    
                    if status_code == 429:
                        # 限流错误 - 读取 Retry-After 头
                        retry_after = int(e.response.headers.get('Retry-After', base_delay * (2 ** attempt)))
                        await asyncio.sleep(retry_after)
                        continue
                        
                    elif status_code == 401:
                        # Token 过期 - 刷新并重试
                        if attempt < max_retries - 1:
                            self.auth._access_token = None
                            await asyncio.sleep(base_delay)
                            continue
                    elif status_code in [500, 502, 503, 504]:
                        # 服务器错误 - 可重试
                        if attempt < max_retries - 1:
                            await asyncio.sleep(base_delay * (2 ** attempt))
                            continue
                    
                    # 其他错误直接抛出
                    raise
            
            raise Exception(f"Max retries ({max_retries}) exceeded for {func.__name__}")
        return wrapper
    return decorator

# 使用示例
@retry_with_backoff(max_retries=3, base_delay=1)
async def get_orders(self, ...):
    ...
```

**工作量**: 4小时

---

### 3. 实现限流管理
**文件**: 新建 `xuanji/adapters/amazon/rate_limiter.py`
**问题**: 无请求速率控制，容易触发 429

**实现方案**:
```python
import time
from typing import Dict, Optional
from dataclasses import dataclass

@dataclass
class RateLimitInfo:
    limit: Optional[float] = None
    remaining: Optional[int] = None
    reset: Optional[float] = None

class RateLimiter:
    """SP-API 限流管理器"""
    
    def __init__(self):
        self._limits: Dict[str, RateLimitInfo] = {}
    
    def update_from_headers(self, api_name: str, headers: Dict) -> None:
        """从响应头更新限流信息"""
        self._limits[api_name] = RateLimitInfo(
            limit=headers.get('x-amzn-RateLimit-Limit'),
            remaining=headers.get('x-amzn-RateLimit-Remaining'),
            reset=headers.get('x-amzn-RateLimit-Reset')
        )
    
    def should_throttle(self, api_name: str) -> bool:
        """判断是否需要节流"""
        info = self._limits.get(api_name)
        if not info or info.remaining is None:
            return False
        return int(info.remaining) < 5
    
    def get_wait_time(self, api_name: str) -> float:
        """获取建议等待时间"""
        info = self._limits.get(api_name)
        if not info or info.reset is None:
            return 1.0
        
        wait = float(info.reset) - time.time()
        return max(wait, 0)
```

**工作量**: 3小时

---

### 4. 实现 Token 并发安全
**文件**: `xuanji/adapters/amazon/sp_api.py`
**问题**: 当前 Token 缓存可能在并发下出现问题

**修复方案**:
```python
import asyncio
from datetime import datetime, timedelta

class AmazonAuth:
    """Amazon LWA (Login with Amazon) 认证 - 线程安全版"""
    
    TOKEN_ENDPOINT = "https://api.amazon.com/auth/o2/token"
    
    def __init__(self):
        self.client_id = settings.AMAZON_CLIENT_ID
        self.client_secret = settings.AMAZON_CLIENT_SECRET
        self.refresh_token = settings.AMAZON_REFRESH_TOKEN
        self._access_token: Optional[str] = None
        self._token_expires: Optional[datetime] = None
        self._lock = asyncio.Lock()
    
    async def get_access_token(self) -> str:
        """获取访问令牌（带缓存和并发安全）"""
        async with self._lock:
            # 检查现有 Token 是否有效（提前5分钟过期）
            if self._access_token and self._token_expires:
                if datetime.utcnow() < self._token_expires - timedelta(minutes=5):
                    return self._access_token
            
            # 刷新 Token
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.TOKEN_ENDPOINT,
                    data={
                        "grant_type": "refresh_token",
                        "refresh_token": self.refresh_token,
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                    },
                )
                response.raise_for_status()
                data = response.json()
                
                self._access_token = data["access_token"]
                expires_in = data.get("expires_in", 3600)
                self._token_expires = datetime.utcnow() + timedelta(seconds=expires_in)
                
                return self._access_token
```

**工作量**: 2小时

---

### 5. 添加请求/响应日志
**文件**: 新建 `xuanji/utils/api_logger.py`
**功能**: 
- 记录所有 API 请求（URL、方法、耗时）
- 记录错误响应详情
- 便于调试和审计

**实现方案**:
```python
import logging
import time
from functools import wraps
from typing import Callable, Any

logger = logging.getLogger("sp_api")

def log_api_call(func: Callable) -> Callable:
    """API 调用日志装饰器"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        method_name = func.__name__
        
        try:
            result = await func(*args, **kwargs)
            elapsed = time.time() - start_time
            logger.info(f"[{method_name}] Success in {elapsed:.2f}s")
            return result
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"[{method_name}] Failed in {elapsed:.2f}s: {e}")
            raise
    
    return wrapper
```

**工作量**: 2小时

---

### 6. 更新配置管理
**文件**: `xuanji/config/settings.py`
**移除**:
- `AWS_ACCESS_KEY_ID` - 不再需要
- `AWS_SECRET_ACCESS_KEY` - 不再需要
- `AWS_REGION` - 不再需要（SP-API 端点已包含区域信息）

**添加**:
- `SP_API_RETRY_MAX_ATTEMPTS = 3`
- `SP_API_RETRY_BASE_DELAY = 1`
- `SP_API_TIMEOUT = 30`

**工作量**: 1小时

---

## 🟡 P2 - 增强功能

### 7. 自授权流程文档
**文件**: 新建 `xuanji/docs/SELF_AUTHORIZATION.md`
**内容**:
1. 在 Seller Central 创建开发者账户
2. 注册应用（选择 Private 类型）
3. 授权应用获取 Refresh Token
4. 配置玄机系统

**工作量**: 2小时

---

### 8. 添加健康检查端点
**文件**: `xuanji/api/v1/health.py`
**功能**: 验证 SP-API 连接状态

**实现**:
```python
@router.get("/health/amazon")
async def check_amazon_connection():
    """检查 Amazon SP-API 连接状态"""
    try:
        # 调用一个简单的 API（如 get_orders 最近1条）
        client = AmazonSPAPI()
        await client.get_orders(max_results=1)
        return {"status": "healthy", "message": "SP-API connection OK"}
    except Exception as e:
        return {"status": "unhealthy", "message": str(e)}
```

**工作量**: 1小时

---

## 📋 文档任务

### 9. 更新 API 参考文档
**文件**: `xuanji/API_REFERENCE.md`
**添加**:
- 2023年10月认证简化说明
- 错误码对照表
- 限流策略说明
- 自授权配置指南

**工作量**: 2小时

---

### 10. 创建故障排查指南
**文件**: `xuanji/docs/TROUBLESHOOTING.md`
**内容**:
- 常见错误及解决方案
- 自授权配置步骤
- Token 刷新问题
- 调试技巧

**工作量**: 2小时

---

## 📊 时间估算

| 优先级 | 任务 | 工时 |
|-------|------|------|
| P1 | 清理历史遗留代码 | 2h |
| P1 | 错误处理和重试机制 | 4h |
| P1 | 限流管理 | 3h |
| P1 | Token 并发安全 | 2h |
| P1 | 请求/响应日志 | 2h |
| P1 | 配置管理更新 | 1h |
| P2 | 自授权流程文档 | 2h |
| P2 | 健康检查端点 | 1h |
| DOC | API 参考更新 | 2h |
| DOC | 故障排查指南 | 2h |
| **总计** | | **21小时** |

---

## ✅ 验收标准

1. **P1 任务完成**:
   - [ ] 沙箱端点测试通过
   - [ ] 生产端点测试通过
   - [ ] 能正确获取订单数据
   - [ ] 能正确处理 A+ Content API

2. **错误处理**:
   - [ ] 429 错误自动重试
   - [ ] 401 错误自动刷新 Token
   - [ ] 500 错误指数退避重试
   - [ ] 其他错误正确抛出

3. **性能**:
   - [ ] 429 错误率 < 1%
   - [ ] Token 刷新不影响并发请求
   - [ ] API 调用日志完整

---

*由千影基于 SP-API 最新文档分析生成*
*更新: 修正 AWS SigV4 误解，2023年10月后不再需要*
