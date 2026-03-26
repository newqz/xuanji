"""
Amazon SP-API 路由 - A+ Content API
A+内容管理接口
"""
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.amazon.sp_api import amazon_client

router = APIRouter()


@router.get("/content-documents")
async def search_content_documents(
    marketplace_id: str = Query(..., description="市场ID（如 ATVPDKIKX0DER）"),
):
    """
    搜索A+内容文档
    
    获取所有已创建的A+内容列表
    """
    try:
        documents = await amazon_client.search_content_documents(marketplace_id)
        return {
            "success": True,
            "data": documents,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"搜索A+内容失败: {str(e)}"
        )


@router.get("/content-documents/{content_key}")
async def get_content_document(
    content_key: str,
    marketplace_id: str = Query(..., description="市场ID"),
    include: Optional[str] = Query("CONTENTS,METADATA", description="包含的数据集"),
):
    """
    获取A+内容文档详情
    
    - **content_key**: 内容引用键
    - **marketplace_id**: 市场ID
    - **include**: 包含的数据集（CONTENTS, METADATA）
    """
    try:
        included_data = include.split(",") if include else None
        document = await amazon_client.get_content_document(
            content_key, marketplace_id, included_data
        )
        return {
            "success": True,
            "data": document,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取A+内容失败: {str(e)}"
        )


@router.post("/content-documents")
async def create_content_document(
    marketplace_id: str = Query(..., description="市场ID"),
    content_data: Dict[str, Any] = None,
):
    """
    创建A+内容文档
    
    content_data 示例:
    ```json
    {
        "name": "Brand Story",
        "contentType": "EBC",
        "locale": "en-US",
        "contentModuleList": [
            {
                "contentModuleType": "StandardImageTextOverlay",
                "standardImageTextOverlay": {
                    "overlayText": {"value": "Welcome to Our Brand"}
                }
            }
        ]
    }
    ```
    """
    try:
        result = await amazon_client.create_content_document(marketplace_id, content_data or {})
        return {
            "success": True,
            "message": "A+内容已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建A+内容失败: {str(e)}"
        )


@router.post("/content-documents/{content_key}")
async def update_content_document(
    content_key: str,
    marketplace_id: str = Query(..., description="市场ID"),
    content_data: Dict[str, Any] = None,
):
    """更新A+内容文档"""
    try:
        result = await amazon_client.update_content_document(content_key, marketplace_id, content_data or {})
        return {
            "success": True,
            "message": "A+内容已更新",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新A+内容失败: {str(e)}"
        )


@router.get("/content-documents/{content_key}/asins")
async def list_content_asin_relations(
    content_key: str,
    marketplace_id: str = Query(..., description="市场ID"),
):
    """
    获取A+内容与ASIN的关联列表
    
    查看哪些ASIN已关联此A+内容
    """
    try:
        relations = await amazon_client.list_content_document_asin_relations(
            content_key, marketplace_id
        )
        return {
            "success": True,
            "data": relations,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取ASIN关联失败: {str(e)}"
        )


@router.post("/content-documents/{content_key}/asins")
async def post_content_asin_relations(
    content_key: str,
    marketplace_id: str = Query(..., description="市场ID"),
    asins: List[str] = None,
):
    """
    将A+内容关联到ASIN
    
    - **asins**: ASIN列表
    
    将A+内容绑定到指定产品上显示
    """
    try:
        result = await amazon_client.post_content_document_asin_relations(
            content_key, marketplace_id, asins or []
        )
        return {
            "success": True,
            "message": f"A+内容已关联到 {len(asins or [])} 个ASIN",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"关联ASIN失败: {str(e)}"
        )
