#!/usr/bin/env python3
"""
Amazon SP-API Tokens API 适配器
获取受限数据令牌 (Restricted Data Token, RDT) 以访问 PII 数据

官方文档:
- https://developer-docs.amazon.com/sp-api/docs/tokens-api-use-case-guide
- https://developer-docs.amazon.com/sp-api/docs/authorization-with-the-restricted-data-token

关键概念:
- RDT (Restricted Data Token): 受限数据令牌
- PII (Personally Identifiable Information): 个人身份信息
- 受限资源: 返回买家地址、电话等敏感信息的 API 操作

使用场景:
1. 获取订单中的买家地址 (配送需要)
2. 获取买家电话号码 (配送联系)
3. 获取其他 PII 数据

注意:
- 调用受限操作时，使用 RDT 替代 LWA access token
- RDT 有有效期，需要合理管理
- 需要特定的 API 权限才能使用
"""
from typing import Any, Dict, List, Optional

import httpx

from config.settings import settings


class TokensAPI:
    """
    Tokens API - 受限数据令牌管理
    
    功能:
    - 创建受限数据令牌 (RDT)
    - 管理 PII 数据访问
    - 支持批量获取 RDT
    
    使用流程:
    1. 确定需要访问的受限资源 (API path)
    2. 调用 create_restricted_data_token() 获取 RDT
    3. 使用 RDT 调用受限 API (替代 LWA token)
    4. RDT 过期后重新获取
    """
    
    # API 端点
    BASE_URL = "https://sellingpartnerapi-na.amazon.com"
    ENDPOINT = "/tokens/2021-03-01"
    
    # 常见的受限资源路径
    RESTRICTED_RESOURCES = {
        # 订单相关 - 包含买家地址、电话
        "order_buyer_info": {
            "method": "GET",
            "path": "/orders/v0/orders/{orderId}/buyerInfo",
            "data_elements": ["buyerEmail", "buyerName"]
        },
        "order_address": {
            "method": "GET", 
            "path": "/orders/v0/orders/{orderId}/address",
            "data_elements": ["shippingAddress"]
        },
        "order_items_buyer_info": {
            "method": "GET",
            "path": "/orders/v0/orders/{orderId}/orderItems/buyerInfo",
            "data_elements": ["buyerInfo"]
        },
    }
    
    def __init__(self, marketplace: str = "ATVPDKIKX0DER"):
        self.marketplace = marketplace
        self.auth = self._get_auth()
        # RDT 缓存 (path -> {token, expires_at})
        self._rdt_cache: Dict[str, Dict[str, Any]] = {}
    
    def _get_auth(self):
        """获取认证信息"""
        from adapters.amazon.sp_api import AmazonSPAPI
        client = AmazonSPAPI(marketplace=self.marketplace)
        return client.auth
    
    async def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        access_token = await self.auth.get_access_token()
        return {
            "x-amz-access-token": access_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    
    async def create_restricted_data_token(
        self,
        restricted_resources: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        创建受限数据令牌 (RDT)
        
        Args:
            restricted_resources: 受限资源列表
                [
                    {
                        "method": "GET",
                        "path": "/orders/v0/orders/123/buyerInfo",
                        "dataElements": ["buyerEmail", "buyerName"]
                    }
                ]
                
        Returns:
            {
                "restrictedDataToken": "Atz...",
                "expiresIn": 3600  # 有效期(秒)
            }
            
        Example:
            # 获取订单买家信息
            resources = [{
                "method": "GET",
                "path": f"/orders/v0/orders/{order_id}/buyerInfo",
                "dataElements": ["buyerEmail", "buyerName"]
            }]
            result = await tokens_api.create_restricted_data_token(resources)
            rdt = result["restrictedDataToken"]
        """
        headers = await self._get_headers()
        
        body = {
            "restrictedResources": restricted_resources
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}/restrictedDataToken",
                headers=headers,
                json=body
            )
            response.raise_for_status()
            return response.json()
    
    async def get_rdt_for_order_buyer_info(self, order_id: str) -> str:
        """
        获取订单买家信息的 RDT (便捷方法)
        
        Args:
            order_id: 订单ID
            
        Returns:
            RDT 字符串
            
        Example:
            rdt = await tokens_api.get_rdt_for_order_buyer_info("111-1234567-1234567")
            # 然后使用 RDT 调用订单 API
        """
        # 检查缓存
        cache_key = f"order_buyer_info_{order_id}"
        if cache_key in self._rdt_cache:
            cached = self._rdt_cache[cache_key]
            # 检查是否过期 (提前5分钟过期)
            import time
            if cached["expires_at"] > time.time() + 300:
                return cached["token"]
        
        # 创建新的 RDT
        resources = [{
            "method": "GET",
            "path": f"/orders/v0/orders/{order_id}/buyerInfo",
            "dataElements": ["buyerEmail", "buyerName"]
        }]
        
        result = await self.create_restricted_data_token(resources)
        rdt = result.get("restrictedDataToken")
        expires_in = result.get("expiresIn", 3600)
        
        # 缓存 RDT
        import time
        self._rdt_cache[cache_key] = {
            "token": rdt,
            "expires_at": time.time() + expires_in
        }
        
        return rdt
    
    async def get_rdt_for_order_address(self, order_id: str) -> str:
        """
        获取订单配送地址的 RDT (便捷方法)
        
        Args:
            order_id: 订单ID
            
        Returns:
            RDT 字符串
        """
        cache_key = f"order_address_{order_id}"
        if cache_key in self._rdt_cache:
            cached = self._rdt_cache[cache_key]
            import time
            if cached["expires_at"] > time.time() + 300:
                return cached["token"]
        
        resources = [{
            "method": "GET",
            "path": f"/orders/v0/orders/{order_id}/address",
            "dataElements": ["shippingAddress"]
        }]
        
        result = await self.create_restricted_data_token(resources)
        rdt = result.get("restrictedDataToken")
        expires_in = result.get("expiresIn", 3600)
        
        import time
        self._rdt_cache[cache_key] = {
            "token": rdt,
            "expires_at": time.time() + expires_in
        }
        
        return rdt
    
    async def get_order_with_pii(self, order_id: str) -> Dict[str, Any]:
        """
        获取包含 PII 的订单详情 (完整流程示例)
        
        Args:
            order_id: 订单ID
            
        Returns:
            包含买家信息的订单详情
            
        Note:
            这是一个示例方法，展示如何使用 RDT
            实际调用订单 API 需要在 sp_api.py 中实现
        """
        # 1. 获取 RDT
        rdt = await self.get_rdt_for_order_buyer_info(order_id)
        
        # 2. 使用 RDT 调用订单 API (示例)
        # 实际实现应该调用 Orders API 的 buyerInfo 端点
        # 这里返回 RDT 和调用说明
        return {
            "orderId": order_id,
            "restrictedDataToken": rdt,
            "message": "Use this RDT to call /orders/v0/orders/{orderId}/buyerInfo",
            "note": "Implement actual API call in Orders API module"
        }
    
    def clear_cache(self):
        """清除 RDT 缓存"""
        self._rdt_cache.clear()
    
    def get_cache_status(self) -> Dict[str, Any]:
        """获取缓存状态"""
        import time
        now = time.time()
        
        valid_tokens = 0
        expired_tokens = 0
        
        for key, value in self._rdt_cache.items():
            if value["expires_at"] > now:
                valid_tokens += 1
            else:
                expired_tokens += 1
        
        return {
            "total_cached": len(self._rdt_cache),
            "valid_tokens": valid_tokens,
            "expired_tokens": expired_tokens
        }


# 便捷函数
async def get_rdt_for_order(order_id: str, marketplace: str = "ATVPDKIKX0DER") -> str:
    """便捷函数：获取订单 RDT"""
    api = TokensAPI(marketplace=marketplace)
    return await api.get_rdt_for_order_buyer_info(order_id)


async def create_rdt(resources: List[Dict[str, Any]], marketplace: str = "ATVPDKIKX0DER") -> Dict[str, Any]:
    """便捷函数：创建 RDT"""
    api = TokensAPI(marketplace=marketplace)
    return await api.create_restricted_data_token(resources)
