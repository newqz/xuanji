"""
Amazon SP-API 路由 - 核心接口 (Orders, Inventory)
保持向后兼容的基础路由
"""
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from adapters.amazon.sp_api import amazon_client
from models.schemas import InventoryListResponse, Order, OrderListResponse, OrderStatus

router = APIRouter()


# ======================================
# 订单接口 (Orders API)
# ======================================

@router.get("/orders", response_model=OrderListResponse)
async def get_orders(
    days: int = Query(7, ge=1, le=60, description="查询最近几天的订单"),
    status: Optional[str] = Query(None, description="订单状态过滤 (Pending/Shipped/Delivered/Cancelled)"),
    limit: int = Query(50, ge=1, le=100, description="返回数量限制"),
):
    """获取Amazon订单列表"""
    try:
        created_after = datetime.utcnow() - timedelta(days=days)
        
        orders = await amazon_client.get_orders(
            created_after=created_after,
            order_status=status,
            max_results=limit,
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
async def get_order_detail(order_id: str):
    """获取订单详情（包含商品明细）"""
    try:
        order = await amazon_client.get_order(order_id)
        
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
# 库存接口 (FBA Inventory API)
# ======================================

@router.get("/inventory", response_model=InventoryListResponse)
async def get_inventory(
    sku: Optional[str] = Query(None, description="SKU过滤"),
):
    """获取FBA库存信息"""
    try:
        sku_list = [sku] if sku else None
        inventory = await amazon_client.get_inventory(sku_list=sku_list)
        
        return InventoryListResponse(
            success=True,
            message=f"获取到 {len(inventory)} 个SKU库存",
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
    """获取店铺基本信息和可用API列表"""
    return {
        "success": True,
        "data": {
            "platform": "amazon",
            "marketplace": "ATVPDKIKX0DER",
            "marketplace_name": "United States",
            "store_id": "amazon_us_01",
            "status": "active",
            "available_apis": [
                "Orders API",
                "FBA Inventory API",
                "Catalog Items API",
                "Pricing API",
                "Reports API",
                "Listings Items API",
                "A+ Content API",
                "Feeds API",
                "Notifications API",
                "Product Fees API",
            ],
        }
    }
