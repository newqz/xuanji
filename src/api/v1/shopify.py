"""
Shopify Admin API 路由
"""
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.shopify.admin_api import shopify_client
from models.schemas import InventoryListResponse, Order, OrderListResponse

router = APIRouter()


# ======================================
# 订单接口
# ======================================

@router.get("/orders", response_model=OrderListResponse)
async def get_orders(
    status: Optional[str] = Query(None, description="订单状态 (open/closed/cancelled)"),
    days: int = Query(7, ge=1, le=60, description="查询最近几天的订单"),
    limit: int = Query(50, ge=1, le=250, description="返回数量限制 (最大250)"),
):
    """
    获取Shopify订单列表
    
    - **status**: 可选，按状态过滤 (open/closed/cancelled)
    - **days**: 查询最近几天的订单（1-60）
    - **limit**: 返回数量（1-250）
    """
    try:
        created_at_min = datetime.utcnow() - timedelta(days=days)
        
        orders = await shopify_client.get_orders(
            status=status,
            created_at_min=created_at_min,
            limit=limit,
        )
        
        return OrderListResponse(
            success=True,
            message=f"获取到 {len(orders)} 个订单",
            data=orders,
            total=len(orders),
            page=1,
            page_size=limit,
            has_more=False,
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取订单失败: {str(e)}"
        )


@router.get("/orders/{order_id}", response_model=Order)
async def get_order_detail(order_id: int):
    """
    获取订单详情
    
    - **order_id**: Shopify订单ID (数字)
    """
    try:
        order = await shopify_client.get_order(order_id)
        
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"订单 {order_id} 不存在"
            )
        
        return order
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取订单详情失败: {str(e)}"
        )


# ======================================
# 产品接口
# ======================================

@router.get("/products")
async def get_products(
    limit: int = Query(50, ge=1, le=250, description="返回数量限制"),
):
    """
    获取产品列表
    
    - **limit**: 返回数量（1-250）
    """
    try:
        products = await shopify_client.get_products(limit=limit)
        
        return {
            "success": True,
            "message": f"获取到 {len(products)} 个产品",
            "data": products,
            "total": len(products),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取产品失败: {str(e)}"
        )


# ======================================
# 库存接口
# ======================================

@router.get("/inventory", response_model=InventoryListResponse)
async def get_inventory():
    """
    获取库存信息
    """
    try:
        inventory = await shopify_client.get_inventory_levels()
        
        return InventoryListResponse(
            success=True,
            message=f"获取到 {len(inventory)} 个库存记录",
            data=inventory,
            total=len(inventory),
            page=1,
            page_size=len(inventory),
            has_more=False,
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取库存失败: {str(e)}"
        )


# ======================================
# 店铺信息
# ======================================

@router.get("/store/info")
async def get_store_info():
    """获取店铺基本信息"""
    try:
        shop_info = await shopify_client.get_shop_info()
        
        return {
            "success": True,
            "data": {
                "platform": "shopify",
                "shop_id": shop_info.get("id"),
                "name": shop_info.get("name"),
                "domain": shop_info.get("domain"),
                "myshopify_domain": shop_info.get("myshopify_domain"),
                "email": shop_info.get("email"),
                "currency": shop_info.get("currency"),
                "timezone": shop_info.get("timezone"),
                "plan_name": shop_info.get("plan_name"),
                "created_at": shop_info.get("created_at"),
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取店铺信息失败: {str(e)}"
        )


# ======================================
# 商品编辑接口
# ======================================

from pydantic import BaseModel, Field

class ProductUpdate(BaseModel):
    """更新商品请求模型"""
    title: Optional[str] = Field(None, description="商品标题")
    body_html: Optional[str] = Field(None, description="商品描述(HTML)")
    vendor: Optional[str] = Field(None, description="供应商/品牌")
    product_type: Optional[str] = Field(None, description="商品类型")
    tags: Optional[str] = Field(None, description="标签，逗号分隔")


class ProductCreate(BaseModel):
    """创建商品请求模型"""
    title: str = Field(..., description="商品标题")
    body_html: Optional[str] = Field(None, description="商品描述(HTML)")
    vendor: Optional[str] = Field(None, description="供应商/品牌")
    product_type: Optional[str] = Field(None, description="商品类型")
    tags: Optional[str] = Field(None, description="标签，逗号分隔")


@router.get("/products/{product_id}")
async def get_product_detail(product_id: int):
    """
    获取商品详情
    
    - **product_id**: Shopify商品ID
    """
    try:
        product = await shopify_client.get_product(product_id)
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"商品 {product_id} 不存在"
            )
        
        return {
            "success": True,
            "data": product
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取商品失败: {str(e)}"
        )


@router.post("/products")
async def create_product(product: ProductCreate):
    """
    创建新商品
    
    **请求示例**:
    ```json
    {
        "title": "AI生成的商品标题",
        "body_html": "<p>AI生成的商品描述...</p>",
        "vendor": "NEWQZ",
        "product_type": "家居装饰",
        "tags": "AI生成,文创,热销"
    }
    ```
    """
    try:
        result = await shopify_client.create_product(product.dict(exclude_none=True))
        return {
            "success": True,
            "message": "商品创建成功",
            "data": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建商品失败: {str(e)}"
        )


@router.put("/products/{product_id}")
async def update_product(product_id: int, product: ProductUpdate):
    """
    更新商品信息
    
    **请求示例**:
    ```json
    {
        "title": "优化后的标题（灵犀AI生成）",
        "body_html": "<p>优化后的描述...</p>",
        "tags": "AI优化,SEO关键词"
    }
    ```
    """
    try:
        result = await shopify_client.update_product(
            product_id, 
            product.dict(exclude_none=True)
        )
        return {
            "success": True,
            "message": "商品更新成功",
            "data": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新商品失败: {str(e)}"
        )


@router.delete("/products/{product_id}")
async def delete_product(product_id: int):
    """
    删除商品
    
    ⚠️ **警告**: 删除后无法恢复，请谨慎操作！
    """
    try:
        success = await shopify_client.delete_product(product_id)
        
        if success:
            return {
                "success": True,
                "message": f"商品 {product_id} 已删除"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="删除商品失败"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除商品失败: {str(e)}"
        )
