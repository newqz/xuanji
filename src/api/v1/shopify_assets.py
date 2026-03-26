"""
Shopify 资源管理 API
管理图片、视频等资源文件
"""
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from adapters.shopify.asset_manager import asset_manager
from adapters.shopify.theme_manager import theme_manager

router = APIRouter()


# ======================================
# 数据模型
# ======================================

class ImageUploadRequest(BaseModel):
    """图片上传请求"""
    filename: str = Field(..., description="文件名，如 hero-banner.jpg")
    image_data: str = Field(..., description="图片数据 (URL 或 Base64)")
    image_type: str = Field("URL", description="数据类型: URL 或 BASE64")


class AltTextUpdateRequest(BaseModel):
    """Alt文本更新请求"""
    alt_text: str = Field(..., description="Alt文本")


# ======================================
# 文件列表
# ======================================

@router.get("/assets/files")
async def list_files(
    limit: int = 50,
    query: Optional[str] = None
):
    """
    获取店铺文件列表
    
    **参数**:
    - `limit`: 返回数量
    - `query`: 搜索关键词 (可选)
    
    **返回**:
    - 文件列表，包含图片、视频等
    """
    try:
        files = await asset_manager.get_files(first=limit, query=query)
        
        # 分类统计
        images = [f for f in files if f.get("type") == "image"]
        videos = [f for f in files if f.get("type") == "video"]
        
        return {
            "success": True,
            "message": f"找到 {len(files)} 个文件",
            "data": {
                "files": files,
                "summary": {
                    "total": len(files),
                    "images": len(images),
                    "videos": len(videos)
                }
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取文件列表失败: {str(e)}"
        )


@router.get("/assets/stats")
async def get_asset_stats():
    """
    获取资源统计信息
    
    **返回**:
    - 文件总数
    - 图片/视频数量
    - 图片尺寸分布
    """
    try:
        stats = await asset_manager.get_asset_stats()
        
        return {
            "success": True,
            "message": "统计完成",
            "data": stats
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计失败: {str(e)}"
        )


# ======================================
# 图片上传
# ======================================

@router.post("/assets/upload-to-theme")
async def upload_image_to_theme(request: ImageUploadRequest):
    """
    上传图片到主题资源目录
    
    **用途**: 上传Hero Banner、产品图等
    
    **请求示例**:
    ```json
    {
        "filename": "hero-banner.jpg",
        "image_data": "https://example.com/image.jpg",
        "image_type": "URL"
    }
    ```
    
    **注意**: 
    - 图片会保存在主题的 assets/ 目录
    - 可通过 /cdn/shop/ 访问
    """
    try:
        # 获取当前主题
        main_theme = await theme_manager.get_main_theme()
        if not main_theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有找到当前主题"
            )
        
        theme_id = main_theme["id"]
        
        # 上传图片
        result = await asset_manager.upload_image_to_theme(
            theme_id=theme_id,
            filename=request.filename,
            image_data=request.image_data,
            image_type=request.image_type
        )
        
        if not result.get("success"):
            return {
                "success": False,
                "message": "上传失败",
                "data": result.get("errors")
            }
        
        return {
            "success": True,
            "message": "图片上传成功",
            "data": result
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"上传失败: {str(e)}"
        )


@router.post("/assets/upload-from-url")
async def upload_from_url(filename: str, image_url: str):
    """
    从URL上传图片
    
    **快捷方式**: 直接提供URL上传
    
    **参数**:
    - `filename`: 目标文件名
    - `image_url`: 源图片URL
    """
    try:
        main_theme = await theme_manager.get_main_theme()
        if not main_theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有找到当前主题"
            )
        
        result = await asset_manager.upload_image_from_url(
            theme_id=main_theme["id"],
            filename=filename,
            image_url=image_url
        )
        
        if not result.get("success"):
            return {
                "success": False,
                "message": "上传失败",
                "data": result.get("errors")
            }
        
        return {
            "success": True,
            "message": "图片上传成功",
            "data": result
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"上传失败: {str(e)}"
        )


# ======================================
# 文件管理
# ======================================

@router.delete("/assets/files/{file_id}")
async def delete_file(file_id: str):
    """
    删除文件
    
    ⚠️ **警告**: 删除后无法恢复！
    """
    try:
        await asset_manager.delete_file(file_id)
        
        return {
            "success": True,
            "message": f"文件 {file_id} 已删除"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除失败: {str(e)}"
        )


@router.put("/assets/files/{file_id}/alt")
async def update_file_alt(file_id: str, request: AltTextUpdateRequest):
    """
    更新图片Alt文本 (SEO优化)
    
    **用途**: 优化图片SEO，提高搜索排名
    
    **参数**:
    - `alt_text`: 描述图片内容的文本
    
    **建议**:
    - 描述图片内容
    - 包含相关关键词
    - 保持在125字符以内
    """
    try:
        result = await asset_manager.update_file_alt(file_id, request.alt_text)
        
        if not result.get("success"):
            return {
                "success": False,
                "message": "更新失败",
                "data": result.get("errors")
            }
        
        return {
            "success": True,
            "message": "Alt文本已更新",
            "data": result.get("file")
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新失败: {str(e)}"
        )


# ======================================
# 批量操作
# ======================================

@router.post("/assets/optimize-all-images")
async def optimize_all_images():
    """
    批量优化所有图片
    
    **功能**: 
    - 检查缺失Alt文本的图片
    - 生成优化建议
    - 提供批量更新方案
    
    **返回**:
    - 需要优化的图片列表
    - AI生成的Alt文本建议
    """
    try:
        files = await asset_manager.get_files(first=250)
        
        # 找出没有Alt文本的图片
        images_without_alt = [
            f for f in files
            if f.get("type") == "image" and not f.get("alt")
        ]
        
        # 生成建议 (模拟AI)
        suggestions = []
        for img in images_without_alt[:5]:  # 最多5个示例
            suggestions.append({
                "file_id": img["id"],
                "filename": img.get("url", "").split("/")[-1],
                "suggested_alt": f"产品展示图片 - {img.get('width', 0)}x{img.get('height', 0)}",
                "reason": "图片缺少Alt文本，影响SEO"
            })
        
        return {
            "success": True,
            "message": f"发现 {len(images_without_alt)} 张图片需要优化",
            "data": {
                "total_images": len([f for f in files if f.get("type") == "image"]),
                "missing_alt": len(images_without_alt),
                "suggestions": suggestions,
                "batch_update_endpoint": "/v1/shopify/assets/batch-update-alt"
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"优化分析失败: {str(e)}"
        )


# ======================================
# 快捷操作
# ======================================

@router.post("/assets/quick-upload-hero")
async def quick_upload_hero(image_url: str):
    """
    快速上传Hero Banner
    
    **快捷方式**: 一键上传Hero图片
    
    **自动命名**: hero-banner-{timestamp}.jpg
    """
    from datetime import datetime
    
    timestamp = datetime.now().strftime("%Y%m%d")
    filename = f"hero-banner-{timestamp}.jpg"
    
    return await upload_from_url(filename, image_url)
