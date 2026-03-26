"""
Amazon SP-API 路由 - Catalog Items API
产品目录查询接口
"""
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.amazon.sp_api import amazon_client

router = APIRouter()


@router.get("/items/{asin}")
async def get_catalog_item(
    asin: str,
    include: Optional[str] = Query("summaries,images", description="包含的数据类型 (summaries,attributes,images,salesRanks)"),
):
    """
    获取产品目录详情
    
    - **asin**: Amazon产品标识符
    - **include**: 包含的数据类型，逗号分隔
    """
    try:
        included_data = include.split(",") if include else None
        item = await amazon_client.get_catalog_item(asin, included_data)
        return {
            "success": True,
            "data": item,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取产品目录失败: {str(e)}"
        )


@router.get("/search")
async def search_catalog_items(
    keywords: Optional[str] = Query(None, description="搜索关键词"),
    identifiers: Optional[str] = Query(None, description="标识符列表，逗号分隔（如ASIN列表）"),
    identifier_type: str = Query("ASIN", description="标识符类型 (ASIN, EAN, GTIN, etc.)"),
    include: Optional[str] = Query("summaries", description="包含的数据类型"),
    limit: int = Query(10, ge=1, le=20, description="最大返回数量"),
):
    """
    搜索产品目录
    
    - **keywords**: 搜索关键词
    - **identifiers**: 标识符列表（如 B08N5WRWNW,B08N5M7S6K）
    - **identifier_type**: 标识符类型
    - **include**: 包含的数据类型
    - **limit**: 最大返回数量（1-20）
    """
    try:
        identifier_list = identifiers.split(",") if identifiers else None
        included_data = include.split(",") if include else None
        
        items = await amazon_client.search_catalog_items(
            keywords=keywords,
            identifiers=identifier_list,
            identifier_type=identifier_type,
            included_data=included_data,
            max_results=limit,
        )
        
        return {
            "success": True,
            "message": f"搜索到 {len(items)} 个产品",
            "data": items,
            "total": len(items),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"搜索产品目录失败: {str(e)}"
        )
