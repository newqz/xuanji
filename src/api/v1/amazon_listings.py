"""
Amazon SP-API 路由 - Listings Items API
Listing管理接口
"""
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException, status

from adapters.amazon.sp_api import amazon_client

router = APIRouter()


@router.get("/{seller_id}/{sku}")
async def get_listing_item(seller_id: str, sku: str):
    """
    获取Listing详情
    
    - **seller_id**: 卖家ID
    - **sku**: 商品SKU
    """
    try:
        item = await amazon_client.get_listing_item(seller_id, sku)
        return {
            "success": True,
            "data": item,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取Listing失败: {str(e)}"
        )


@router.put("/{seller_id}/{sku}")
async def put_listing_item(
    seller_id: str,
    sku: str,
    product_data: Dict[str, Any],
):
    """
    创建或更新Listing
    
    product_data 示例:
    ```json
    {
        "productType": "LUGGAGE",
        "attributes": {
            "item_name": [{"value": "Premium Travel Backpack"}],
            "brand": [{"value": "YourBrand"}],
            "bullet_point": [{"value": "High quality material"}],
            "price": [{"value": 49.99, "currency": "USD"}]
        }
    }
    ```
    """
    try:
        result = await amazon_client.put_listing_item(seller_id, sku, product_data)
        return {
            "success": True,
            "message": "Listing已更新",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新Listing失败: {str(e)}"
        )


@router.patch("/{seller_id}/{sku}")
async def patch_listing_item(
    seller_id: str,
    sku: str,
    patches: List[Dict[str, Any]],
):
    """
    部分更新Listing (JSON Patch)
    
    patches 示例:
    ```json
    [
        {"op": "replace", "path": "/attributes/price", "value": [{"value": 39.99, "currency": "USD"}]}
    ]
    ```
    """
    try:
        result = await amazon_client.patch_listing_item(seller_id, sku, patches)
        return {
            "success": True,
            "message": "Listing已部分更新",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"部分更新Listing失败: {str(e)}"
        )


@router.delete("/{seller_id}/{sku}")
async def delete_listing_item(seller_id: str, sku: str):
    """删除Listing"""
    try:
        result = await amazon_client.delete_listing_item(seller_id, sku)
        return {
            "success": True,
            "message": "Listing已删除",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除Listing失败: {str(e)}"
        )
