"""
Shopify Webhook API 路由
接收实时事件推送并管理Webhook订阅
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field

from adapters.shopify.webhook_handler import shopify_webhook
from adapters.shopify.graphql_client import shopify_gql_client

router = APIRouter()


class WebhookSubscriptionCreate(BaseModel):
    """创建Webhook订阅请求"""
    topic: str = Field(..., description="Webhook主题", example="orders/create")
    callback_url: str = Field(..., description="回调URL", example="https://xuanji.newqz.com/webhooks/shopify")
    format: str = Field("JSON", description="数据格式", example="JSON")
    fields: Optional[List[str]] = Field(None, description="指定字段(可选)")
    metafield_namespaces: Optional[List[str]] = Field(None, description="Metafield命名空间")


class WebhookSubscriptionUpdate(BaseModel):
    """更新Webhook订阅请求"""
    callback_url: Optional[str] = Field(None, description="新的回调URL")
    fields: Optional[List[str]] = Field(None, description="指定字段")


class WebhookSubscriptionResponse(BaseModel):
    """Webhook订阅响应"""
    success: bool
    message: str
    data: Optional[dict] = None


# ======================================
# Webhook 接收端点
# ======================================

@router.post("/receive")
async def receive_webhook(
    request: Request,
    topic: str = Header(..., alias="X-Shopify-Topic"),
    shop_domain: str = Header(..., alias="X-Shopify-Shop-Domain"),
    api_version: str = Header(..., alias="X-Shopify-Api-Version"),
    webhook_id: str = Header(..., alias="X-Shopify-Webhook-Id"),
    triggered_at: str = Header(None, alias="X-Shopify-Triggered-At"),
    signature: str = Header(None, alias="X-Shopify-Hmac-Sha256"),
):
    """
    接收Shopify Webhook推送
    
    **Headers**:
    - `X-Shopify-Topic`: 事件主题 (如: orders/create)
    - `X-Shopify-Shop-Domain`: 店铺域名
    - `X-Shopify-Api-Version`: API版本
    - `X-Shopify-Webhook-Id`: Webhook唯一ID
    - `X-Shopify-Triggered-At`: 触发时间
    - `X-Shopify-Hmac-Sha256`: HMAC签名
    
    **支持的事件**:
    - `orders/create` - 新订单
    - `orders/updated` - 订单更新
    - `orders/paid` - 订单付款
    - `orders/fulfilled` - 订单发货
    - `products/create` - 新产品
    - `products/update` - 产品更新
    - `products/delete` - 产品删除
    - `inventory_levels/update` - 库存更新
    - `app/uninstalled` - 应用卸载
    
    **示例**:
    Shopify会自动推送事件到这个端点
    """
    try:
        result = await shopify_webhook.process_webhook(
            request=request,
            topic=topic,
            shop_domain=shop_domain,
            api_version=api_version,
            webhook_id=webhook_id,
            triggered_at=triggered_at,
            signature=signature,
        )
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"处理Webhook失败: {str(e)}"
        )


# ======================================
# Webhook 订阅管理
# ======================================

@router.post("/subscriptions", response_model=WebhookSubscriptionResponse)
async def create_webhook_subscription(subscription: WebhookSubscriptionCreate):
    """
    创建Webhook订阅
    
    **用途**: 告诉Shopify在特定事件发生时推送通知
    
    **示例**:
    ```json
    {
        "topic": "orders/create",
        "callback_url": "https://xuanji.newqz.com/webhooks/shopify",
        "format": "JSON"
    }
    ```
    """
    try:
        mutation = """
        mutation webhookSubscriptionCreate($topic: WebhookSubscriptionTopic!, $webhookSubscription: WebhookSubscriptionInput!) {
          webhookSubscriptionCreate(topic: $topic, webhookSubscription: $webhookSubscription) {
            webhookSubscription {
              id
              topic
              callbackUrl
              format
              createdAt
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "topic": subscription.topic.upper().replace("/", "_"),
            "webhookSubscription": {
                "callbackUrl": subscription.callback_url,
                "format": subscription.format,
            }
        }
        
        if subscription.fields:
            variables["webhookSubscription"]["fields"] = subscription.fields
        if subscription.metafield_namespaces:
            variables["webhookSubscription"]["metafieldNamespaces"] = subscription.metafield_namespaces
        
        result = await shopify_gql_client._execute(mutation, variables)
        create_result = result.get("webhookSubscriptionCreate", {})
        
        errors = create_result.get("userErrors", [])
        if errors:
            return WebhookSubscriptionResponse(
                success=False,
                message=f"创建失败: {errors[0].get('message')}",
                data={"errors": errors}
            )
        
        subscription_data = create_result.get("webhookSubscription", {})
        
        return WebhookSubscriptionResponse(
            success=True,
            message="Webhook订阅创建成功",
            data={
                "id": subscription_data.get("id", "").split("/")[-1],
                "topic": subscription_data.get("topic"),
                "callback_url": subscription_data.get("callbackUrl"),
                "format": subscription_data.get("format"),
                "created_at": subscription_data.get("createdAt"),
            }
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建Webhook订阅失败: {str(e)}"
        )


@router.get("/subscriptions")
async def list_webhook_subscriptions(limit: int = 50):
    """
    列出所有Webhook订阅
    
    查看当前配置的所有Webhook
    """
    try:
        query = f"""
        {{
          webhookSubscriptions(first: {limit}) {{
            edges {{
              node {{
                id
                topic
                callbackUrl
                format
                createdAt
                updatedAt
              }}
            }}
          }}
        }}
        """
        
        result = await shopify_gql_client._execute(query)
        subscriptions_data = result.get("webhookSubscriptions", {}).get("edges", [])
        
        subscriptions = []
        for edge in subscriptions_data:
            node = edge.get("node", {})
            subscriptions.append({
                "id": node.get("id", "").split("/")[-1],
                "topic": node.get("topic"),
                "callback_url": node.get("callbackUrl"),
                "format": node.get("format"),
                "created_at": node.get("createdAt"),
                "updated_at": node.get("updatedAt"),
            })
        
        return {
            "success": True,
            "message": f"找到 {len(subscriptions)} 个Webhook订阅",
            "data": subscriptions
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取Webhook订阅失败: {str(e)}"
        )


@router.delete("/subscriptions/{subscription_id}")
async def delete_webhook_subscription(subscription_id: str):
    """
    删除Webhook订阅
    
    停止接收特定事件的推送
    """
    try:
        mutation = """
        mutation webhookSubscriptionDelete($id: ID!) {
          webhookSubscriptionDelete(id: $id) {
            deletedWebhookSubscriptionId
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "id": f"gid://shopify/WebhookSubscription/{subscription_id}"
        }
        
        result = await shopify_gql_client._execute(mutation, variables)
        delete_result = result.get("webhookSubscriptionDelete", {})
        
        errors = delete_result.get("userErrors", [])
        if errors:
            return {
                "success": False,
                "message": f"删除失败: {errors[0].get('message')}"
            }
        
        return {
            "success": True,
            "message": f"Webhook订阅 {subscription_id} 已删除"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除Webhook订阅失败: {str(e)}"
        )


# ======================================
# 快捷配置
# ======================================

@router.post("/setup-default")
async def setup_default_webhooks(base_url: str):
    """
    快速设置默认Webhook订阅
    
    **用途**: 一键配置常用的Webhook
    
    Args:
        base_url: 基础URL (如: https://xuanji.newqz.com)
    
    **创建的订阅**:
    - orders/create - 新订单通知
    - orders/updated - 订单更新
    - products/update - 产品更新
    - inventory_levels/update - 库存更新
    """
    topics = [
        "ORDERS_CREATE",
        "ORDERS_UPDATED",
        "PRODUCTS_UPDATE",
        "INVENTORY_LEVELS_UPDATE",
    ]
    
    results = []
    
    for topic in topics:
        try:
            mutation = """
            mutation webhookSubscriptionCreate($topic: WebhookSubscriptionTopic!, $webhookSubscription: WebhookSubscriptionInput!) {
              webhookSubscriptionCreate(topic: $topic, webhookSubscription: $webhookSubscription) {
                webhookSubscription {
                  id
                  topic
                }
                userErrors {
                  field
                  message
                }
              }
            }
            """
            
            variables = {
                "topic": topic,
                "webhookSubscription": {
                    "callbackUrl": f"{base_url}/webhooks/shopify",
                    "format": "JSON"
                }
            }
            
            result = await shopify_gql_client._execute(mutation, variables)
            create_result = result.get("webhookSubscriptionCreate", {})
            
            errors = create_result.get("userErrors", [])
            if errors:
                results.append({
                    "topic": topic,
                    "success": False,
                    "error": errors[0].get("message")
                })
            else:
                subscription_data = create_result.get("webhookSubscription", {})
                results.append({
                    "topic": topic,
                    "success": True,
                    "id": subscription_data.get("id", "").split("/")[-1]
                })
        
        except Exception as e:
            results.append({
                "topic": topic,
                "success": False,
                "error": str(e)
            })
    
    success_count = sum(1 for r in results if r.get("success"))
    
    return {
        "success": success_count > 0,
        "message": f"成功创建 {success_count}/{len(topics)} 个Webhook订阅",
        "data": results
    }


# ======================================
# Webhook 测试
# ======================================

@router.post("/test/{topic}")
async def test_webhook(topic: str, payload: Optional[dict] = None):
    """
    测试Webhook处理器
    
    模拟Shopify发送Webhook事件
    
    **用途**: 开发和调试时测试处理逻辑
    
    **示例**:
    ```json
    POST /webhooks/shopify/test/orders/create
    {
        "id": 123456,
        "name": "#1001",
        "customer": {
            "first_name": "测试",
            "last_name": "用户"
        }
    }
    ```
    """
    import asyncio
    
    # 构建测试事件
    event = {
        "webhook_id": "test-webhook-id",
        "topic": topic,
        "shop_domain": settings.SHOPIFY_SHOP_URL,
        "api_version": "2025-01",
        "triggered_at": datetime.utcnow().isoformat(),
        "received_at": datetime.utcnow().isoformat(),
        "data": payload or {"test": True},
    }
    
    # 调用处理器
    await shopify_webhook._call_handlers(topic, event)
    
    return {
        "success": True,
        "message": f"已触发 {topic} 的测试处理",
        "event": event
    }


# ======================================
# 文档和列表
# ======================================

@router.get("/topics")
async def list_available_topics():
    """
    列出可用的Webhook主题
    
    查看Shopify支持的所有事件类型
    """
    topics = {
        "orders": [
            "orders/create",
            "orders/updated",
            "orders/edited",
            "orders/cancelled",
            "orders/paid",
            "orders/partially_fulfilled",
            "orders/fulfilled",
        ],
        "products": [
            "products/create",
            "products/update",
            "products/delete",
        ],
        "inventory": [
            "inventory_levels/create",
            "inventory_levels/update",
            "inventory_levels/delete",
            "inventory_levels/connect",
        ],
        "customers": [
            "customers/create",
            "customers/update",
            "customers/delete",
            "customers/disable",
            "customers/enable",
        ],
        "app": [
            "app/uninstalled",
            "app/scopes_update",
        ],
        "shop": [
            "shop/update",
        ],
    }
    
    return {
        "success": True,
        "message": f"共 {sum(len(v) for v in topics.values())} 个可用主题",
        "data": topics
    }
