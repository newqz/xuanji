"""
GraphQL API 限流和重试处理器
处理Shopify API的查询成本限制和请求限流

文档: https://shopify.dev/docs/api/usage/limits
"""
import asyncio
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, TypeVar

import httpx

T = TypeVar('T')


@dataclass
class RateLimitStatus:
    """限流状态"""
    requested_cost: int
    available_points: int
    maximum_points: int
    restore_rate: float  # 每秒恢复点数
    currently_available: int


@dataclass
class RetryConfig:
    """重试配置"""
    max_retries: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    retry_on: tuple = (429, 500, 502, 503, 504)


class GraphQLThrottlingHandler:
    """
    GraphQL 限流处理器
    
    Shopify GraphQL API限制:
    - 每秒恢复50积分 (leak rate)
    - 最大桶容量1000积分
    - 每个查询有计算成本
    """
    
    def __init__(self, restore_rate: float = 50.0, max_points: int = 1000):
        self.restore_rate = restore_rate
        self.max_points = max_points
        self.current_points = max_points
        self.last_update = time.time()
        self._lock = asyncio.Lock()
    
    async def update_points(self, status: RateLimitStatus):
        """更新可用积分"""
        async with self._lock:
            # 计算自上次更新以来恢复的积分
            now = time.time()
            elapsed = now - self.last_update
            recovered = elapsed * self.restore_rate
            
            self.current_points = min(
                status.available_points + recovered,
                self.max_points
            )
            self.last_update = now
    
    async def wait_if_needed(self, requested_cost: int) -> float:
        """
        检查是否需要等待
        
        Returns:
            需要等待的秒数
        """
        async with self._lock:
            # 恢复积分
            now = time.time()
            elapsed = now - self.last_update
            recovered = elapsed * self.restore_rate
            self.current_points = min(self.current_points + recovered, self.max_points)
            self.last_update = now
            
            # 检查是否需要等待
            if requested_cost > self.current_points:
                wait_time = (requested_cost - self.current_points) / self.restore_rate
                return wait_time
            
            return 0.0
    
    async def consume_points(self, cost: int):
        """消耗积分"""
        async with self._lock:
            self.current_points -= cost
            self.current_points = max(0, self.current_points)


class RetryHandler:
    """
    重试处理器
    
    实现指数退避重试策略
    """
    
    def __init__(self, config: Optional[RetryConfig] = None):
        self.config = config or RetryConfig()
    
    def calculate_delay(self, attempt: int, retry_after: Optional[int] = None) -> float:
        """
        计算重试延迟
        
        Args:
            attempt: 当前尝试次数 (从0开始)
            retry_after: 服务器建议的等待时间(秒)
        
        Returns:
            延迟秒数
        """
        if retry_after:
            return retry_after
        
        delay = self.config.base_delay * (self.config.exponential_base ** attempt)
        return min(delay, self.config.max_delay)
    
    async def execute_with_retry(
        self,
        func: Callable[..., T],
        *args,
        **kwargs
    ) -> T:
        """
        带重试的执行
        
        Args:
            func: 要执行的异步函数
            *args, **kwargs: 函数参数
        
        Returns:
            函数执行结果
        
        Raises:
            Exception: 重试耗尽后抛出最后一个异常
        """
        last_exception = None
        
        for attempt in range(self.config.max_retries + 1):
            try:
                return await func(*args, **kwargs)
            
            except httpx.HTTPStatusError as e:
                last_exception = e
                status_code = e.response.status_code
                
                # 检查是否应该重试
                if status_code not in self.config.retry_on:
                    raise  # 不重试的错误直接抛出
                
                if attempt == self.config.max_retries:
                    break  # 重试次数已用完
                
                # 获取Retry-After头
                retry_after = e.response.headers.get("Retry-After")
                if retry_after:
                    try:
                        retry_after = int(retry_after)
                    except ValueError:
                        retry_after = None
                
                delay = self.calculate_delay(attempt, retry_after)
                print(f"[Retry] 请求失败 ({status_code})，{delay:.1f}秒后重试 ({attempt + 1}/{self.config.max_retries})")
                await asyncio.sleep(delay)
            
            except Exception as e:
                last_exception = e
                if attempt == self.config.max_retries:
                    break
                
                delay = self.calculate_delay(attempt)
                print(f"[Retry] 请求异常，{delay:.1f}秒后重试 ({attempt + 1}/{self.config.max_retries})")
                await asyncio.sleep(delay)
        
        # 重试次数已用完
        raise last_exception or Exception("未知错误")


class ShopifyGraphQLClientWithThrottling:
    """
    带限流和重试的Shopify GraphQL客户端
    
    增强版客户端，自动处理:
    - 查询成本计算
    - 限流等待
    - 指数退避重试
    """
    
    def __init__(
        self,
        shop_url: str,
        access_token: str,
        api_version: str = "2025-01"
    ):
        self.shop_url = shop_url
        self.access_token = access_token
        self.api_version = api_version
        self.endpoint = f"https://{shop_url}/admin/api/{api_version}/graphql.json"
        
        # 限流处理器
        self.throttling = GraphQLThrottlingHandler()
        
        # 重试处理器
        self.retry = RetryHandler(RetryConfig(
            max_retries=3,
            base_delay=1.0,
            max_delay=30.0,
        ))
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "X-Shopify-Access-Token": self.access_token,
            "Content-Type": "application/json",
        }
    
    async def execute(
        self,
        query: str,
        variables: Optional[Dict] = None,
        handle_throttling: bool = True
    ) -> Dict[str, Any]:
        """
        执行GraphQL查询 (带限流和重试)
        
        Args:
            query: GraphQL查询
            variables: 变量
            handle_throttling: 是否处理限流
        
        Returns:
            查询结果
        """
        if handle_throttling:
            return await self._execute_with_throttling(query, variables)
        else:
            return await self._execute_with_retry(query, variables)
    
    async def _execute_with_throttling(
        self,
        query: str,
        variables: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """带限流控制的执行"""
        # 1. 先执行一次查询，获取成本信息
        result = await self._execute_with_retry(query, variables)
        
        # 2. 检查扩展信息
        extensions = result.get("extensions", {})
        cost = extensions.get("cost", {})
        
        if cost:
            requested_cost = cost.get("requestedQueryCost", 0)
            throttle_status = cost.get("throttleStatus", {})
            
            available = throttle_status.get("currentlyAvailable", 1000)
            maximum = throttle_status.get("maximumAvailable", 1000)
            restore_rate = throttle_status.get("restoreRate", 50.0)
            
            # 更新限流状态
            await self.throttling.update_points(RateLimitStatus(
                requested_cost=requested_cost,
                available_points=available,
                maximum_points=maximum,
                restore_rate=restore_rate,
                currently_available=available
            ))
            
            # 3. 检查是否需要等待
            wait_time = await self.throttling.wait_if_needed(requested_cost)
            if wait_time > 0:
                print(f"[Throttling] 等待 {wait_time:.1f} 秒以恢复API额度...")
                await asyncio.sleep(wait_time)
            
            # 4. 消耗积分
            await self.throttling.consume_points(requested_cost)
        
        return result
    
    async def _execute_with_retry(
        self,
        query: str,
        variables: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """带重试的执行"""
        async def _do_execute():
            headers = self._get_headers()
            payload = {"query": query}
            if variables:
                payload["variables"] = variables
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.endpoint,
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
        
        return await self.retry.execute_with_retry(_do_execute)
    
    async def execute_bulk_optimized(
        self,
        queries: list,
        max_concurrent: int = 5
    ) -> list:
        """
        批量执行查询 (并发控制)
        
        使用信号量限制并发数，避免触发限流
        
        Args:
            queries: 查询列表 [(query, variables), ...]
            max_concurrent: 最大并发数
        
        Returns:
            结果列表
        """
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def _execute_one(query_data):
            async with semaphore:
                query, variables = query_data
                return await self.execute(query, variables)
        
        results = await asyncio.gather(
            *[_execute_one(q) for q in queries],
            return_exceptions=True
        )
        
        return results


# 便捷函数
async def with_retry(
    func: Callable[..., T],
    max_retries: int = 3,
    *args,
    **kwargs
) -> T:
    """简单重试包装器"""
    retry_handler = RetryHandler(RetryConfig(max_retries=max_retries))
    return await retry_handler.execute_with_retry(func, *args, **kwargs)
