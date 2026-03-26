"""
Amazon Messaging API v1 适配器
买家消息管理

灵犀集成点:
- 自动发送订单确认消息
- 定制化消息模板
- 客户沟通自动化
- 负面反馈处理

官方文档: https://developer-docs.amazon.com/sp-api/docs/messaging-api-v1-reference
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx

from config.settings import settings


class AmazonMessagingAPI:
    """
    Amazon Messaging API v1 客户端
    
    核心功能:
    - 查询订单可用消息类型
    - 发送各类买家消息
    - 获取消息属性
    
    消息类型:
    - 确认订单详情 (ConfirmOrderDetails)
    - 确认配送详情 (ConfirmDeliveryDetails)
    - 确认服务详情 (ConfirmServiceDetails)
    - 法律披露 (LegalDisclosure)
    - 负面反馈移除请求 (NegativeFeedbackRemoval)
    - 定制详情确认 (ConfirmCustomizationDetails)
    - 数字访问密钥 (DigitalAccessKey)
    - 意外问题通知 (UnexpectedProblem)
    - 发送发票 (SendInvoice)
    """
    
    BASE_URL = "https://sellingpartnerapi-na.amazon.com"
    API_VERSION = "v1"
    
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
    # 1. 消息操作查询
    # ==========================================================
    
    async def get_messaging_actions_for_order(
        self,
        order_id: str,
    ) -> Dict[str, Any]:
        """
        获取订单可用的消息操作
        
        返回该订单可以使用的消息类型列表。
        
        Args:
            order_id: Amazon 订单 ID
            
        Returns:
            {
                "_links": {...},
                "_embedded": {
                    "actions": [
                        {
                            "name": "confirmOrderDetails",
                            "href": "...",
                            "title": "Confirm Order Details"
                        }
                    ]
                }
            }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def get_attributes(
        self,
        order_id: str,
    ) -> Dict[str, Any]:
        """
        获取订单消息属性
        
        返回该订单的消息相关属性。
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/attributes",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 2. 消息发送操作
    # ==========================================================
    
    async def create_confirm_order_details(
        self,
        order_id: str,
        message: str,
    ) -> Dict[str, Any]:
        """
        发送订单详情确认消息
        
        向买家发送消息，确认订单详情或询问订单相关问题。
        
        Args:
            order_id: 订单 ID
            message: 消息内容
        """
        headers = await self._get_headers()
        
        body = {
            "text": message,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/confirmOrderDetails",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def create_confirm_delivery_details(
        self,
        order_id: str,
        message: str,
    ) -> Dict[str, Any]:
        """
        发送配送详情确认消息
        
        向买家确认配送详情。
        """
        headers = await self._get_headers()
        
        body = {
            "text": message,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/confirmDeliveryDetails",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def create_confirm_service_details(
        self,
        order_id: str,
        message: str,
    ) -> Dict[str, Any]:
        """
        发送服务详情确认消息
        
        向买家确认服务详情（适用于服务类订单）。
        """
        headers = await self._get_headers()
        
        body = {
            "text": message,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/confirmServiceDetails",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def create_legal_disclosure(
        self,
        order_id: str,
        message: str,
    ) -> Dict[str, Any]:
        """
        发送法律披露消息
        
        发送法律相关的披露信息。
        """
        headers = await self._get_headers()
        
        body = {
            "text": message,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/legalDisclosure",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def create_negative_feedback_removal(
        self,
        order_id: str,
        message: str,
    ) -> Dict[str, Any]:
        """
        发送负面反馈移除请求
        
        请求买家移除负面反馈。
        
        注意: 必须谨慎使用，遵守亚马逊政策。
        """
        headers = await self._get_headers()
        
        body = {
            "text": message,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/negativeFeedbackRemoval",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def create_confirm_customization_details(
        self,
        order_id: str,
        message: str,
        customization_details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        发送定制详情确认消息
        
        向买家确认定制商品的详情。
        """
        headers = await self._get_headers()
        
        body = {
            "text": message,
        }
        
        if customization_details:
            body["customizationDetails"] = customization_details
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/confirmCustomizationDetails",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def create_digital_access_key(
        self,
        order_id: str,
        text: str,
        attachments: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        发送数字访问密钥
        
        向买家发送数字产品的访问密钥。
        
        Args:
            order_id: 订单 ID
            text: 消息文本
            attachments: 附件列表
        """
        headers = await self._get_headers()
        
        body = {
            "text": text,
        }
        
        if attachments:
            body["attachments"] = attachments
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/digitalAccessKey",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def create_unexpected_problem(
        self,
        order_id: str,
        message: str,
    ) -> Dict[str, Any]:
        """
        发送意外问题通知
        
        通知买家订单处理中遇到的意外问题。
        """
        headers = await self._get_headers()
        
        body = {
            "text": message,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/unexpectedProblem",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def send_invoice(
        self,
        order_id: str,
        invoice_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        发送发票
        
        向买家发送发票。
        
        Args:
            invoice_data: 发票数据
                {
                    "attachments": [
                        {
                            "name": "invoice.pdf",
                            "content": "base64encoded..."
                        }
                    ]
                }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messaging/{self.API_VERSION}/orders/{order_id}/messages/invoice",
                headers=headers,
                json=invoice_data,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 3. 灵犀集成友好方法
    # ==========================================================
    
    async def send_order_confirmation(
        self,
        order_id: str,
        custom_message: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        发送订单确认消息 (灵犀专用)
        
        使用标准模板发送订单确认消息。
        """
        if not custom_message:
            custom_message = (
                "感谢您购买我们的产品！我们已收到您的订单，正在为您准备发货。"
                "如有任何问题，请随时联系我们。感谢您的支持！"
            )
        
        return await self.create_confirm_order_details(
            order_id=order_id,
            message=custom_message,
        )
    
    async def send_delivery_confirmation(
        self,
        order_id: str,
        carrier_name: str,
        tracking_number: str,
    ) -> Dict[str, Any]:
        """
        发送配送确认消息 (灵犀专用)
        
        发送包含物流信息的配送确认。
        """
        message = (
            f"您好！您的订单已通过 {carrier_name} 发出。\n"
            f"物流跟踪号: {tracking_number}\n"
            f"您可以在 {carrier_name} 官网查询配送状态。\n"
            f"感谢您的购买！"
        )
        
        return await self.create_confirm_delivery_details(
            order_id=order_id,
            message=message,
        )
    
    async def get_available_message_types(
        self,
        order_id: str,
    ) -> List[str]:
        """
        获取订单可用的消息类型列表 (灵犀专用)
        
        返回可用于该订单的消息类型名称列表。
        """
        actions = await self.get_messaging_actions_for_order(order_id)
        
        available_types = []
        embedded = actions.get("_embedded", {})
        action_list = embedded.get("actions", [])
        
        for action in action_list:
            available_types.append(action.get("name", ""))
        
        return available_types


# 全局 Messaging API 客户端实例
messaging_client = AmazonMessagingAPI()
