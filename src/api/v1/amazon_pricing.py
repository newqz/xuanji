"""
Amazon SP-API 路由 - Pricing API
价格查询接口
"""
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.amazon.sp_api import amazon_client

router = APIRouter()


@router.get("/competitive")
async def get_competitive_pricing(
    asins: str = Query(..., description="ASIN列表，逗号分隔（如 B08N5WRWNW,B08N5M7S6K）"),
):
    """
    获取竞争价格信息
    
    - **asins**: ASIN列表，逗号分隔（最多20个）
    
    返回包含购物车价格、最低价格等竞争信息
    """
    try:
        asin_list = [a.strip() for a in asins.split(",")][:20]
        pricing = await amazon_client.get_competitive_pricing(asin_list)
        
        return {
            "success": True,
            "message": f"获取到 {len(pricing)} 个产品的定价信息",
            "data": pricing,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取定价信息失败: {str(e)}"
        )


@router.get("/offers/{asin}")
async def get_item_offers(
    asin: str,
    condition: str = Query("New", description="商品状况 (New, Used, Collectible, Refurbished)"),
):
    """
    获取商品报价信息
    
    - **asin**: ASIN
    - **condition**: 商品状况
    
    返回最低价格、购物车价格、所有报价等
    """
    try:
        offers = await amazon_client.get_item_offers(asin, condition)
        return {
            "success": True,
            "data": offers,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取报价信息失败: {str(e)}"
        )
