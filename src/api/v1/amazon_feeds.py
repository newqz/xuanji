"""
Amazon SP-API 路由 - Feeds API
Feed管理接口
"""
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.amazon.sp_api import amazon_client

router = APIRouter()


@router.post("/")
async def create_feed(
    feed_type: str = Query(..., description="Feed类型"),
    content: str = Query(..., description="Feed内容（XML或JSON）"),
    content_type: str = Query("text/xml", description="内容类型"),
):
    """
    创建并提交Feed
    
    常用Feed类型:
    - `POST_PRODUCT_DATA`: 产品数据
    - `POST_INVENTORY_AVAILABILITY_DATA`: 库存更新
    - `POST_PRODUCT_PRICING_DATA`: 价格更新
    - `POST_PRODUCT_IMAGE_DATA`: 产品图片
    - `JSON_LISTINGS_FEED`: JSON格式Listing（推荐）
    
    这是一个组合接口，会完成：创建文档→上传内容→提交处理
    """
    try:
        # 1. 创建Feed文档
        doc = await amazon_client.create_feed_document(content_type)
        upload_url = doc.get("url")
        doc_id = doc.get("feedDocumentId")
        
        # 2. 上传内容
        upload_success = await amazon_client.upload_feed_document(
            upload_url, content, content_type
        )
        
        if not upload_success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="上传Feed内容失败"
            )
        
        # 3. 创建Feed任务
        feed = await amazon_client.create_feed(feed_type, doc_id)
        
        return {
            "success": True,
            "message": "Feed已提交",
            "feed_id": feed.get("feedId"),
            "document_id": doc_id,
            "data": feed,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建Feed失败: {str(e)}"
        )


@router.get("/{feed_id}")
async def get_feed_status(feed_id: str):
    """
    获取Feed处理状态
    
    状态说明:
    - `IN_QUEUE`: 排队中
    - `IN_PROGRESS`: 处理中
    - `DONE`: 完成
    - `CANCELLED`: 已取消
    - `FATAL`: 失败
    """
    try:
        feed = await amazon_client.get_feed(feed_id)
        
        return {
            "success": True,
            "feed_id": feed_id,
            "status": feed.get("processingStatus"),
            "data": feed,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取Feed状态失败: {str(e)}"
        )
