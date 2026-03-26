"""
SP-API 限流管理器

管理 API 限流信息，防止触发 429 错误
"""
import time
import asyncio
from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class RateLimitInfo:
    """限流信息"""
    limit: Optional[float] = None          # 每秒请求数限制
    remaining: Optional[int] = None        # 剩余请求数
    reset: Optional[float] = None          # 重置时间戳
    last_updated: Optional[float] = None   # 最后更新时间


class RateLimiter:
    """SP-API 限流管理器
    
    使用说明:
        limiter = RateLimiter()
        
        # 更新限流信息（从响应头）
        limiter.update_from_headers("orders", response.headers)
        
        # 检查是否需要节流
        if limiter.should_throttle("orders"):
            wait_time = limiter.get_wait_time("orders")
            await asyncio.sleep(wait_time)
    """
    
    def __init__(self):
        self._limits: Dict[str, RateLimitInfo] = {}
        self._default_limit = 0.5  # 默认每秒0.5个请求
    
    def update_from_headers(self, api_name: str, headers: Dict) -> None:
        """从响应头更新限流信息
        
        Args:
            api_name: API 名称（如 "orders", "catalog" 等）
            headers: HTTP 响应头
        """
        try:
            self._limits[api_name] = RateLimitInfo(
                limit=float(headers.get('x-amzn-RateLimit-Limit', 0)),
                remaining=int(headers.get('x-amzn-RateLimit-Remaining', 0)) if 'x-amzn-RateLimit-Remaining' in headers else None,
                reset=float(headers.get('x-amzn-RateLimit-Reset', 0)) if 'x-amzn-RateLimit-Reset' in headers else None,
                last_updated=time.time()
            )
        except (ValueError, TypeError):
            # 如果解析失败，忽略
            pass
    
    def should_throttle(self, api_name: str, threshold: int = 5) -> bool:
        """判断是否需要节流
        
        Args:
            api_name: API 名称
            threshold: 剩余请求数阈值，低于此值则节流
            
        Returns:
            True 如果需要节流
        """
        info = self._limits.get(api_name)
        if not info or info.remaining is None:
            return False
        return int(info.remaining) < threshold
    
    def get_wait_time(self, api_name: str) -> float:
        """获取建议等待时间
        
        Args:
            api_name: API 名称
            
        Returns:
            建议等待时间（秒）
        """
        info = self._limits.get(api_name)
        if not info or info.reset is None:
            # 使用默认限流
            return 1.0 / self._default_limit
        
        wait = info.reset - time.time()
        return max(wait, 0.1)  # 至少等待 0.1 秒
    
    def get_limit(self, api_name: str) -> Optional[float]:
        """获取 API 的限流值"""
        info = self._limits.get(api_name)
        return info.limit if info else None
    
    def get_remaining(self, api_name: str) -> Optional[int]:
        """获取 API 的剩余请求数"""
        info = self._limits.get(api_name)
        return info.remaining if info else None
    
    def clear(self, api_name: str = None) -> None:
        """清除限流信息
        
        Args:
            api_name: 要清除的 API 名称，None 表示清除所有
        """
        if api_name:
            self._limits.pop(api_name, None)
        else:
            self._limits.clear()


class AdaptiveRateLimiter(RateLimiter):
    """自适应限流管理器
    
    根据历史请求情况自动调整请求速率
    """
    
    def __init__(self):
        super().__init__()
        self._request_times: Dict[str, list] = {}
        self._window_size = 60  # 60秒窗口
    
    def record_request(self, api_name: str) -> None:
        """记录请求时间"""
        now = time.time()
        if api_name not in self._request_times:
            self._request_times[api_name] = []
        
        # 添加当前请求时间
        self._request_times[api_name].append(now)
        
        # 清理过期的记录
        cutoff = now - self._window_size
        self._request_times[api_name] = [
            t for t in self._request_times[api_name] if t > cutoff
        ]
    
    def get_current_rate(self, api_name: str) -> float:
        """获取当前请求速率（每秒）"""
        if api_name not in self._request_times:
            return 0.0
        
        now = time.time()
        cutoff = now - self._window_size
        recent_requests = [t for t in self._request_times[api_name] if t > cutoff]
        
        if not recent_requests:
            return 0.0
        
        return len(recent_requests) / self._window_size
    
    async def throttle_if_needed(self, api_name: str) -> None:
        """根据需要节流"""
        # 首先检查官方限流头
        if self.should_throttle(api_name):
            wait_time = self.get_wait_time(api_name)
            await asyncio.sleep(wait_time)
        
        # 记录本次请求
        self.record_request(api_name)
