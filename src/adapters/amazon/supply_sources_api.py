#!/usr/bin/env python3
"""
Amazon SP-API Supply Sources API 适配器
多地点库存管理 (Multi-Location Inventory, MLI)

官方文档: https://developer-docs.amazon.com/sp-api/docs/supply-sources-api
"""
from typing import Any, Dict, List, Optional

import httpx

from config.settings import settings


class SupplySourcesAPI:
    """
    Supply Sources API - 多地点库存管理
    
    功能:
    - 创建/更新供应源
    - 管理多地点库存
    - 支持 Multi-Location Inventory (MLI)
    
    应用场景:
    - 多仓库卖家
    - 优化配送速度
    - 库存分配管理
    """
    
    # API 端点
    BASE_URL = "https://sellingpartnerapi-na.amazon.com"
    ENDPOINT = "/supplySources/2020-07-01"
    
    def __init__(self, marketplace: str = "ATVPDKIKX0DER"):
        self.marketplace = marketplace
        self.auth = self._get_auth()
    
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
    
    async def create_supply_source(self, supply_source_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建供应源
        
        Args:
            supply_source_data: 供应源数据
                {
                    "supplySourceCode": "WAREHOUSE_001",
                    "alias": "主仓库",
                    "status": "Active",
                    "address": {
                        "name": "仓库名称",
                        "addressLine1": "街道地址",
                        "city": "城市",
                        "stateOrRegion": "州/省",
                        "postalCode": "邮编",
                        "countryCode": "US"
                    },
                    "timeZone": "America/New_York"
                }
                
        Returns:
            创建的供应源信息
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}/supplySources",
                headers=headers,
                json=supply_source_data
            )
            response.raise_for_status()
            return response.json()
    
    async def update_supply_source(
        self,
        supply_source_id: str,
        supply_source_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        更新供应源
        
        Args:
            supply_source_id: 供应源ID
            supply_source_data: 更新的供应源数据
            
        Returns:
            更新后的供应源信息
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.BASE_URL}{self.ENDPOINT}/supplySources/{supply_source_id}",
                headers=headers,
                json=supply_source_data
            )
            response.raise_for_status()
            return response.json()
    
    async def get_supply_source(self, supply_source_id: str) -> Dict[str, Any]:
        """
        获取供应源详情
        
        Args:
            supply_source_id: 供应源ID
            
        Returns:
            供应源详细信息
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}{self.ENDPOINT}/supplySources/{supply_source_id}",
                headers=headers
            )
            response.raise_for_status()
            return response.json()
    
    async def list_supply_sources(
        self,
        pagination_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        列出所有供应源
        
        Args:
            pagination_token: 分页令牌 (可选)
            
        Returns:
            供应源列表
        """
        headers = await self._get_headers()
        
        params = {}
        if pagination_token:
            params["paginationToken"] = pagination_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}{self.ENDPOINT}/supplySources",
                headers=headers,
                params=params
            )
            response.raise_for_status()
            return response.json()
    
    async def delete_supply_source(self, supply_source_id: str) -> None:
        """
        删除供应源
        
        Args:
            supply_source_id: 供应源ID
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.BASE_URL}{self.ENDPOINT}/supplySources/{supply_source_id}",
                headers=headers
            )
            response.raise_for_status()
    
    async def update_inventory_for_source(
        self,
        sku: str,
        supply_source_id: str,
        quantity: int,
        fulfillment_channel: str = "MFN"
    ) -> Dict[str, Any]:
        """
        更新特定供应源的库存
        
        注意: 这个操作通常通过 Listings API 或 Feeds API 完成
        这里提供便捷封装
        
        Args:
            sku: SKU
            supply_source_id: 供应源ID
            quantity: 库存数量
            fulfillment_channel: 履行渠道 (MFN, AFN)
            
        Returns:
            更新结果
        """
        # 实际实现需要使用 Listings API 或 JSON_LISTINGS_FEED
        # 这里返回操作说明
        return {
            "message": "库存更新需要通过 Listings API 或 Feeds API 完成",
            "suggestedFeedType": "JSON_LISTINGS_FEED",
            "parameters": {
                "sku": sku,
                "supplySourceId": supply_source_id,
                "quantity": quantity,
                "fulfillmentChannel": fulfillment_channel
            }
        }


# 便捷函数
async def create_warehouse(
    warehouse_code: str,
    alias: str,
    address: Dict[str, str],
    marketplace: str = "ATVPDKIKX0DER"
) -> Dict[str, Any]:
    """
    便捷函数：创建仓库
    
    Args:
        warehouse_code: 仓库代码 (如 "WH_001")
        alias: 仓库别名
        address: 地址信息
            {
                "name": "仓库名称",
                "addressLine1": "街道",
                "city": "城市",
                "stateOrRegion": "州",
                "postalCode": "邮编",
                "countryCode": "US"
            }
    """
    api = SupplySourcesAPI(marketplace=marketplace)
    
    supply_source_data = {
        "supplySourceCode": warehouse_code,
        "alias": alias,
        "status": "Active",
        "address": address,
        "timeZone": "America/New_York"
    }
    
    return await api.create_supply_source(supply_source_data)


async def list_all_warehouses(marketplace: str = "ATVPDKIKX0DER") -> List[Dict[str, Any]]:
    """便捷函数：列出所有仓库"""
    api = SupplySourcesAPI(marketplace=marketplace)
    
    result = await api.list_supply_sources()
    return result.get("supplySources", [])
