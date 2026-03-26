#!/usr/bin/env python3
"""
Amazon SP-API Solicitations API 适配器
向买家发送邀评请求 (产品评价 + 卖家反馈)

官方文档:
- https://developer-docs.amazon.com/sp-api/docs/solicitations-api-use-case-guide
- https://developer-docs.amazon.com/sp-api/docs/solicit-feedback-for-an-order

关键概念:
- 非关键性请求: 非紧急的买家沟通
- 模板邮件: 使用 Amazon 预设模板
- 同时邀请: 可以同时请求产品评价和卖家反馈

使用场景:
- 订单完成后自动邀评
- 提升产品评论数量
- 获取卖家反馈

限制:
- 每个订单只能发送一次邀评
- 必须遵循 FTC 指南
- 不能要求只提供正面评价
"""
from typing import Any, Dict, List, Optional

import httpx

from config.settings import settings


class SolicitationsAPI:
    """
    Solicitations API - 买家邀评管理
    
    功能:
    - 获取订单可用的邀评动作
    - 发送产品评价邀请
    - 发送卖家反馈邀请
    - 同时发送两种邀请
    
    使用流程:
    1. 调用 get_solicitation_actions_for_order() 检查是否可邀评
    2. 调用 send_product_review_and_seller_feedback_solicitation() 发送邀请
    3. 每个订单只能发送一次
    
    最佳实践:
    - 在订单发货后或买家确认收货后发送
    - 不要对同一订单重复发送
    - 遵守 Amazon 的邀评政策
    """
    
    # API 端点
    BASE_URL = "https://sellingpartnerapi-na.amazon.com"
    ENDPOINT = "/solicitations/v1"
    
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
    
    async def get_solicitation_actions_for_order(self, amazon_order_id: str) -> List[Dict[str, Any]]:
        """
        获取订单可用的邀评动作
        
        Args:
            amazon_order_id: Amazon 订单 ID
            
        Returns:
            可用的邀评动作列表
            [
                {
                    "name": "productReviewAndSellerFeedback",
                    "method": "POST",
                    "href": "/solicitations/v1/orders/..."
                }
            ]
            
        Note:
            如果订单已经发送过邀评，或者不符合邀评条件，
            返回的列表可能为空
            
        Example:
            actions = await api.get_solicitation_actions_for_order("111-1234567-1234567")
            if actions:
                print("可以发送邀评")
            else:
                print("不能发送邀评")
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}{self.ENDPOINT}/orders/{amazon_order_id}",
                headers=headers
            )
            response.raise_for_status()
            data = response.json()
            return data.get("_links", {}).get("actions", [])
    
    async def send_product_review_and_seller_feedback_solicitation(
        self,
        amazon_order_id: str
    ) -> Dict[str, Any]:
        """
        发送产品评价和卖家反馈邀请
        
        同时发送一个模板邮件，请求买家:
        - 对产品进行评价
        - 对卖家进行反馈
        
        Args:
            amazon_order_id: Amazon 订单 ID
            
        Returns:
            操作结果
            
        Raises:
            HTTPStatusError: 如果订单不符合邀评条件或已发送过
            
        Example:
            try:
                result = await api.send_product_review_and_seller_feedback_solicitation(
                    "111-1234567-1234567"
                )
                print("邀评发送成功")
            except Exception as e:
                print(f"邀评发送失败: {e}")
                
        Note:
            - 每个订单只能发送一次
            - 邮件使用 Amazon 预设模板
            - 遵循 Amazon 邀评政策
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}/orders/{amazon_order_id}/solicitations/productReviewAndSellerFeedback",
                headers=headers
            )
            response.raise_for_status()
            return {
                "success": True,
                "orderId": amazon_order_id,
                "message": "Solicitation sent successfully"
            }
    
    async def can_solicit_order(self, amazon_order_id: str) -> bool:
        """
        检查订单是否可以发送邀评 (便捷方法)
        
        Args:
            amazon_order_id: Amazon 订单 ID
            
        Returns:
            True 如果可以发送邀评，False 否则
            
        Example:
            if await api.can_solicit_order("111-1234567-1234567"):
                await api.send_product_review_and_seller_feedback_solicitation(order_id)
        """
        try:
            actions = await self.get_solicitation_actions_for_order(amazon_order_id)
            # 检查是否有 productReviewAndSellerFeedback 动作
            for action in actions:
                if action.get("name") == "productReviewAndSellerFeedback":
                    return True
            return False
        except Exception:
            return False
    
    async def solicit_order_if_eligible(self, amazon_order_id: str) -> Dict[str, Any]:
        """
        如果符合条件则发送邀评 (完整流程)
        
        Args:
            amazon_order_id: Amazon 订单 ID
            
        Returns:
            操作结果
            
        Example:
            result = await api.solicit_order_if_eligible("111-1234567-1234567")
            if result["success"]:
                print("邀评已发送")
            else:
                print(f"无法发送邀评: {result['reason']}")
        """
        # 1. 检查是否可以邀评
        can_solicit = await self.can_solicit_order(amazon_order_id)
        
        if not can_solicit:
            return {
                "success": False,
                "orderId": amazon_order_id,
                "reason": "Order is not eligible for solicitation (may already be solicited or not meet criteria)"
            }
        
        # 2. 发送邀评
        try:
            result = await self.send_product_review_and_seller_feedback_solicitation(amazon_order_id)
            return {
                "success": True,
                "orderId": amazon_order_id,
                "message": result.get("message", "Solicitation sent")
            }
        except Exception as e:
            return {
                "success": False,
                "orderId": amazon_order_id,
                "reason": str(e)
            }
    
    async def batch_solicit_orders(
        self,
        order_ids: List[str],
        delay_seconds: int = 2
    ) -> List[Dict[str, Any]]:
        """
        批量发送邀评
        
        Args:
            order_ids: 订单 ID 列表
            delay_seconds: 每个请求之间的延迟(秒)，避免限流
            
        Returns:
            每个订单的处理结果
            
        Example:
            results = await api.batch_solicit_orders([
                "111-1234567-1234567",
                "111-1234567-1234568",
                "111-1234567-1234569"
            ])
            
            for r in results:
                print(f"{r['orderId']}: {'成功' if r['success'] else '失败'}")
        """
        import asyncio
        
        results = []
        
        for order_id in order_ids:
            result = await self.solicit_order_if_eligible(order_id)
            results.append(result)
            
            # 延迟，避免限流
            if delay_seconds > 0:
                await asyncio.sleep(delay_seconds)
        
        return results


# 便捷函数
async def solicit_order(order_id: str, marketplace: str = "ATVPDKIKX0DER") -> Dict[str, Any]:
    """便捷函数：发送邀评"""
    api = SolicitationsAPI(marketplace=marketplace)
    return await api.solicit_order_if_eligible(order_id)


async def can_solicit(order_id: str, marketplace: str = "ATVPDKIKX0DER") -> bool:
    """便捷函数：检查是否可以邀评"""
    api = SolicitationsAPI(marketplace=marketplace)
    return await api.can_solicit_order(order_id)


async def batch_solicit(order_ids: List[str], marketplace: str = "ATVPDKIKX0DER") -> List[Dict[str, Any]]:
    """便捷函数：批量邀评"""
    api = SolicitationsAPI(marketplace=marketplace)
    return await api.batch_solicit_orders(order_ids)
