"""
Amazon Fulfillment Inbound API v2024-03-20 适配器
FBA 入库货件管理

灵犀集成点:
- 自动补货计划生成
- 发货流程自动化
- 入库成本优化
- 货件跟踪监控

官方文档: https://developer-docs.amazon.com/sp-api/docs/fulfillment-inbound-api-v2024-03-20-reference
注意: v0 版本已于 2024-12-20 弃用，此为新版 API
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from enum import Enum

import httpx

from config.settings import settings
from models.schemas import PlatformType


class InboundPlacementOption(str, Enum):
    """入库放置选项"""
    MINIMAL_SPLIT = "MINIMAL_SPLIT"  # 最小分仓
    BEST_FIT = "BEST_FIT"            # 最佳适配
    ALL = "ALL"                      # 所有选项


class ShippingMode(str, Enum):
    """运输模式"""
    SMALL_PARCEL = "SMALL_PARCEL"      # 小包裹
    LESS_THAN_TRUCKLOAD = "LESS_THAN_TRUCKLOAD"  # 零担运输
    FULL_TRUCKLOAD = "FULL_TRUCKLOAD"  # 整车运输


class ShippingSolution(str, Enum):
    """运输解决方案"""
    AMAZON_PARTNERED_CARRIER = "AMAZON_PARTNERED_CARRIER"  # 亚马逊合作承运人
    USE_YOUR_OWN_CARRIER = "USE_YOUR_OWN_CARRIER"          # 使用自己的承运人


class AmazonFBAInboundAPI:
    """
    Amazon Fulfillment Inbound API v2024-03-20 客户端
    
    核心功能:
    - 创建入库计划 (Create Inbound Plan)
    - 管理货件 (Shipments)
    - 获取标签 (Labels)
    - 跟踪物流 (Tracking)
    - 操作货件 (Confirm, Cancel)
    
    工作流程:
    1. createInboundPlan - 创建入库计划
    2. getInboundOperationStatus - 等待计划生成完成
    3. generatePlacementOptions - 生成放置选项
    4. getPlacementOptions - 获取放置选项
    5. confirmPlacementOption - 确认放置选项
    6. generateTransportationOptions - 生成运输选项
    7. getTransportationOptions - 获取运输选项
    8. confirmTransportationOptions - 确认运输选项
    9. getLabels - 获取货件标签
    10. getBillOfLading - 获取提货单
    """
    
    BASE_URL = "https://sellingpartnerapi-na.amazon.com"
    API_VERSION = "2024-03-20"
    
    def __init__(self, marketplace: str = "ATVPDKIKX0DER", region: str = "NA"):
        self.marketplace = marketplace
        self.region = region
        self.base_url = self._get_base_url(region)
        
        # 复用 SP-API 的认证
        from adapters.amazon.sp_api import AmazonAuth
        self.auth = AmazonAuth()
    
    def _get_base_url(self, region: str) -> str:
        """获取区域端点"""
        endpoints = {
            "NA": "https://sellingpartnerapi-na.amazon.com",
            "EU": "https://sellingpartnerapi-eu.amazon.com",
            "FE": "https://sellingpartnerapi-fe.amazon.com",
        }
        return endpoints.get(region, endpoints["NA"])
    
    async def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        access_token = await self.auth.get_access_token()
        return {
            "x-amz-access-token": access_token,
            "Content-Type": "application/json",
        }
    
    # ==========================================================
    # 1. 入库计划管理 (Inbound Plans)
    # ==========================================================
    
    async def create_inbound_plan(
        self,
        source_address: Dict[str, Any],
        items: List[Dict[str, Any]],
        destination_marketplace: str = "ATVPDKIKX0DER",
        label_owner: str = "SELLER",
    ) -> Dict[str, Any]:
        """
        创建入库计划
        
        这是整个入库流程的第一步，创建一个包含商品、数量和发货地址的计划。
        
        Args:
            source_address: 发货地址
                {
                    "addressLine1": "123 Main St",
                    "city": "Seattle",
                    "stateOrProvinceCode": "WA",
                    "postalCode": "98101",
                    "countryCode": "US"
                }
            items: 商品列表
                [
                    {
                        "msku": "SKU001",
                        "quantity": 100,
                        "labelOwner": "SELLER",
                        "prepOwner": "NONE"  # NONE, AMAZON, SELLER
                    }
                ]
            destination_marketplace: 目标市场
            label_owner: 标签所有者 (SELLER, AMAZON)
            
        Returns:
            {
                "inboundPlanId": "...",
                "operationId": "..."
            }
        """
        headers = await self._get_headers()
        
        body = {
            "sourceAddress": source_address,
            "destinationMarketplace": destination_marketplace,
            "items": items,
            "labelOwner": label_owner,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def get_inbound_plan(
        self,
        inbound_plan_id: str,
    ) -> Dict[str, Any]:
        """
        获取入库计划详情
        
        返回入库计划的状态、货件列表、放置选项等信息。
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def list_inbound_plans(
        self,
        status: Optional[str] = None,
        page_size: int = 10,
        pagination_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        获取入库计划列表
        
        Args:
            status: 状态过滤 (ACTIVE, VOIDED, SHIPPED, CLOSED)
            page_size: 每页数量
            pagination_token: 分页令牌
        """
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "pageSize": page_size,
        }
        
        if status:
            params["status"] = status
        if pagination_token:
            params["paginationToken"] = pagination_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def cancel_inbound_plan(
        self,
        inbound_plan_id: str,
    ) -> Dict[str, Any]:
        """
        取消入库计划
        
        只有在货件未确认前才能取消。
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/cancellation",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 2. 货件管理 (Shipments)
    # ==========================================================
    
    async def get_shipment(
        self,
        inbound_plan_id: str,
        shipment_id: str,
    ) -> Dict[str, Any]:
        """获取货件详情"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/shipments/{shipment_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def list_shipments(
        self,
        inbound_plan_id: str,
        page_size: int = 10,
        pagination_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """获取入库计划下的货件列表"""
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "pageSize": page_size,
        }
        
        if pagination_token:
            params["paginationToken"] = pagination_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/shipments",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def update_shipment_tracking_details(
        self,
        inbound_plan_id: str,
        shipment_id: str,
        tracking_details: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        更新货件物流跟踪信息
        
        Args:
            tracking_details:
                {
                    "trackingId": "1Z999AA10123456784",
                    "carrierName": "UPS"
                }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/shipments/{shipment_id}/trackingDetails",
                headers=headers,
                json=tracking_details,
            )
            response.raise_for_status()
            return response.json()
    
    async def confirm_shipment(
        self,
        inbound_plan_id: str,
        shipment_id: str,
    ) -> Dict[str, Any]:
        """
        确认货件
        
        确认货件后，货件将进入 SHIPPED 状态，开始运输到亚马逊仓库。
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/shipments/{shipment_id}/confirmation",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 3. 放置选项管理 (Placement Options)
    # ==========================================================
    
    async def generate_placement_options(
        self,
        inbound_plan_id: str,
    ) -> Dict[str, Any]:
        """
        生成放置选项
        
        根据入库计划生成不同的分仓方案（最小分仓、最佳适配等）。
        这是一个异步操作，需要通过 operationId 查询状态。
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/placementOptions",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def list_placement_options(
        self,
        inbound_plan_id: str,
        page_size: int = 10,
        pagination_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        获取放置选项列表
        
        返回可用的分仓方案，包括费用和目的地仓库。
        """
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "pageSize": page_size,
        }
        
        if pagination_token:
            params["paginationToken"] = pagination_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/placementOptions",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def confirm_placement_option(
        self,
        inbound_plan_id: str,
        placement_option_id: str,
    ) -> Dict[str, Any]:
        """
        确认放置选项
        
        选择一个分仓方案并确认，之后可以生成运输选项。
        """
        headers = await self._get_headers()
        
        body = {
            "placementOptionId": placement_option_id,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/placementOptions/confirmation",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 4. 运输选项管理 (Transportation Options)
    # ==========================================================
    
    async def generate_transportation_options(
        self,
        inbound_plan_id: str,
        placement_option_id: str,
    ) -> Dict[str, Any]:
        """
        生成运输选项
        
        根据已确认的放置选项生成可用的运输方案。
        """
        headers = await self._get_headers()
        
        body = {
            "placementOptionId": placement_option_id,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/transportationOptions",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def list_transportation_options(
        self,
        inbound_plan_id: str,
        page_size: int = 10,
        pagination_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """获取运输选项列表"""
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "pageSize": page_size,
        }
        
        if pagination_token:
            params["paginationToken"] = pagination_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/transportationOptions",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def confirm_transportation_options(
        self,
        inbound_plan_id: str,
        shipment_transportation_configurations: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        确认运输选项
        
        Args:
            shipment_transportation_configurations:
                [
                    {
                        "shipmentId": "shipment-1",
                        "transportationOptionId": "option-1"
                    }
                ]
        """
        headers = await self._get_headers()
        
        body = {
            "shipmentTransportationConfigurations": shipment_transportation_configurations,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/transportationOptions/confirmation",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 5. 标签和文档 (Labels & Documents)
    # ==========================================================
    
    async def get_labels(
        self,
        inbound_plan_id: str,
        shipment_id: str,
        label_type: str = "BARCODE_2D",  # BARCODE_2D, UNIQUE, PALLET
        page_type: str = "A4",  # A4, LETTER, THERMAL
        number_of_labels: int = 1,
    ) -> bytes:
        """
        获取货件标签
        
        返回货件标签的 PDF 文件内容。
        
        Args:
            label_type: 标签类型 (BARCODE_2D, UNIQUE, PALLET)
            page_type: 页面类型 (A4, LETTER, THERMAL)
            number_of_labels: 标签数量
        """
        headers = await self._get_headers()
        
        params = {
            "labelType": label_type,
            "pageType": page_type,
            "numberOfLabels": number_of_labels,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/shipments/{shipment_id}/labels",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.content
    
    async def get_bill_of_lading(
        self,
        inbound_plan_id: str,
        shipment_id: str,
    ) -> bytes:
        """
        获取提货单 (Bill of Lading)
        
        用于卡车运输（LTL/FTL）的提货单。
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/inboundPlans/{inbound_plan_id}/shipments/{shipment_id}/billOfLading",
                headers=headers,
            )
            response.raise_for_status()
            return response.content
    
    # ==========================================================
    # 6. 操作状态查询 (Operation Status)
    # ==========================================================
    
    async def get_operation_status(
        self,
        operation_id: str,
    ) -> Dict[str, Any]:
        """
        获取异步操作状态
        
        createInboundPlan, generatePlacementOptions 等操作是异步的，
        需要通过 operationId 查询处理状态。
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inbound/fba/{self.API_VERSION}/operations/{operation_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 7. 灵犀集成友好方法
    # ==========================================================
    
    async def create_simple_inbound_plan(
        self,
        items: List[Dict[str, Any]],
        source_address: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        创建简化入库计划 (灵犀专用)
        
        简化版本，使用默认地址配置。
        
        Args:
            items: 商品列表 [{ "msku": "SKU001", "quantity": 100 }]
            source_address: 可选，自定义发货地址
        """
        if not source_address:
            # 默认地址（应该从配置读取）
            source_address = {
                "name": "Default Warehouse",
                "addressLine1": "123 Warehouse St",
                "city": "Los Angeles",
                "stateOrProvinceCode": "CA",
                "postalCode": "90001",
                "countryCode": "US",
            }
        
        # 添加默认 labelOwner 和 prepOwner
        formatted_items = []
        for item in items:
            formatted_items.append({
                "msku": item["msku"],
                "quantity": item["quantity"],
                "labelOwner": item.get("labelOwner", "SELLER"),
                "prepOwner": item.get("prepOwner", "NONE"),
            })
        
        return await self.create_inbound_plan(
            source_address=source_address,
            items=formatted_items,
        )
    
    async def get_shipment_summary(
        self,
        inbound_plan_id: str,
    ) -> Dict[str, Any]:
        """
        获取入库计划摘要 (灵犀专用)
        
        返回货件概况，便于快速了解入库状态。
        """
        plan = await self.get_inbound_plan(inbound_plan_id)
        shipments = await self.list_shipments(inbound_plan_id)
        
        shipment_list = shipments.get("shipments", [])
        
        total_boxes = sum(
            s.get("boxCount", 0) for s in shipment_list
        )
        total_units = sum(
            s.get("unitCount", 0) for s in shipment_list
        )
        
        return {
            "inbound_plan_id": inbound_plan_id,
            "status": plan.get("status"),
            "total_shipments": len(shipment_list),
            "total_boxes": total_boxes,
            "total_units": total_units,
            "shipments": [
                {
                    "shipment_id": s.get("shipmentId"),
                    "status": s.get("status"),
                    "destination": s.get("destination", {}).get("warehouseId"),
                    "box_count": s.get("boxCount"),
                    "unit_count": s.get("unitCount"),
                }
                for s in shipment_list
            ],
        }


# 全局 FBA Inbound API 客户端实例
fba_inbound_client = AmazonFBAInboundAPI()
