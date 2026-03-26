"""
Shopify Webhook 处理器
接收和处理Shopify实时事件推送

文档: https://shopify.dev/docs/apps/build/webhooks
"""
import hashlib
import hmac
import json
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

from fastapi import Header, HTTPException, Request, status

from config.settings import settings


class ShopifyWebhookHandler:
    """Shopify Webhook 处理器"""
    
    def __init__(self):
        self.shop_url = settings.SHOPIFY_SHOP_URL
        self.webhook_secret = settings.SHOPIFY_WEBHOOK_SECRET  # 需要在.env中配置
        self.handlers: Dict[str, List[Callable]] = {}
    
    def verify_signature(self, payload: bytes, signature: str) -> bool:
        """
        验证Webhook签名
        
        确保请求来自Shopify
        """
        if not self.webhook_secret:
            # 如果没有配置secret，跳过验证(仅开发环境)
            return True
        
        # 计算HMAC
        expected_signature = hmac.new(
            self.webhook_secret.encode('utf-8'),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        # 比较签名 (防止时序攻击)
        return hmac.compare_digest(expected_signature, signature)
    
    async def process_webhook(
        self,
        request: Request,
        topic: str = Header(..., alias="X-Shopify-Topic"),
        shop_domain: str = Header(..., alias="X-Shopify-Shop-Domain"),
        api_version: str = Header(..., alias="X-Shopify-Api-Version"),
        webhook_id: str = Header(..., alias="X-Shopify-Webhook-Id"),
        triggered_at: str = Header(None, alias="X-Shopify-Triggered-At"),
        signature: str = Header(None, alias="X-Shopify-Hmac-Sha256"),
    ) -> Dict[str, Any]:
        """
        处理传入的Webhook
        
        Args:
            request: FastAPI请求对象
            topic: Webhook主题 (如: orders/create)
            shop_domain: 店铺域名
            api_version: API版本
            webhook_id: Webhook唯一ID
            triggered_at: 触发时间
            signature: HMAC签名
        """
        # 1. 读取原始body
        body = await request.body()
        
        # 2. 验证签名
        if signature and not self.verify_signature(body, signature):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid webhook signature"
            )
        
        # 3. 解析数据
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON payload"
            )
        
        # 4. 构建事件对象
        event = {
            "webhook_id": webhook_id,
            "topic": topic,
            "shop_domain": shop_domain,
            "api_version": api_version,
            "triggered_at": triggered_at,
            "received_at": datetime.utcnow().isoformat(),
            "data": data,
        }
        
        # 5. 调用处理器
        await self._call_handlers(topic, event)
        
        return {
            "success": True,
            "webhook_id": webhook_id,
            "topic": topic,
            "message": "Webhook processed successfully"
        }
    
    def register_handler(self, topic: str, handler: Callable):
        """
        注册Webhook处理器
        
        Args:
            topic: Webhook主题
            handler: 异步处理函数
        """
        if topic not in self.handlers:
            self.handlers[topic] = []
        self.handlers[topic].append(handler)
    
    async def _call_handlers(self, topic: str, event: Dict[str, Any]):
        """调用所有注册的处理器"""
        handlers = self.handlers.get(topic, [])
        
        for handler in handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
            except Exception as e:
                print(f"[Webhook] 处理器错误: {e}")
                # 继续执行其他处理器
    
    # ======================================
    # 内置处理器
    # ======================================
    
    async def handle_order_created(self, event: Dict[str, Any]):
        """处理订单创建事件"""
        data = event.get("data", {})
        order_id = data.get("id")
        order_name = data.get("name")
        customer = data.get("customer", {})
        
        print(f"[Webhook] 新订单: {order_name} (ID: {order_id})")
        print(f"[Webhook] 客户: {customer.get('first_name')} {customer.get('last_name')}")
        
        # TODO: 可以在这里通知灵犀系统
        # await notify_lingxi("new_order", data)
    
    async def handle_order_updated(self, event: Dict[str, Any]):
        """处理订单更新事件"""
        data = event.get("data", {})
        order_id = data.get("id")
        fulfillment_status = data.get("fulfillment_status")
        
        print(f"[Webhook] 订单更新: {order_id}, 状态: {fulfillment_status}")
    
    async def handle_product_updated(self, event: Dict[str, Any]):
        """处理产品更新事件"""
        data = event.get("data", {})
        product_id = data.get("id")
        product_title = data.get("title")
        
        print(f"[Webhook] 产品更新: {product_title} (ID: {product_id})")
    
    async def handle_inventory_updated(self, event: Dict[str, Any]):
        """处理库存更新事件"""
        data = event.get("data", {})
        inventory_item_id = data.get("inventory_item_id")
        available = data.get("available")
        
        print(f"[Webhook] 库存更新: Item {inventory_item_id}, 可用: {available}")
    
    async def handle_app_uninstalled(self, event: Dict[str, Any]):
        """处理应用卸载事件"""
        data = event.get("data", {})
        shop_domain = data.get("shop_domain")
        
        print(f"[Webhook] 应用被卸载: {shop_domain}")
        # TODO: 清理相关数据


# 全局实例
import asyncio
shopify_webhook = ShopifyWebhookHandler()

# 注册内置处理器
shopify_webhook.register_handler("orders/create", shopify_webhook.handle_order_created)
shopify_webhook.register_handler("orders/updated", shopify_webhook.handle_order_updated)
shopify_webhook.register_handler("products/update", shopify_webhook.handle_product_updated)
shopify_webhook.register_handler("inventory_levels/update", shopify_webhook.handle_inventory_updated)
shopify_webhook.register_handler("app/uninstalled", shopify_webhook.handle_app_uninstalled)
