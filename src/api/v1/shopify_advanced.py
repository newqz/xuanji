"""
Shopify 资源管理 + A/B测试 API
管理文件资源和主页A/B测试
"""
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from adapters.shopify.asset_manager import asset_manager
from adapters.shopify.ab_test_manager import ab_test_manager

router = APIRouter()


# ======================================
# 数据模型
# ======================================

class ImageUploadRequest(BaseModel):
    """图片上传请求"""
    filename: str = Field(..., description="文件名，如 hero-banner.jpg")
    image_data: str = Field(..., description="图片数据 (URL 或 Base64)")
    image_type: str = Field("URL", description="数据类型: URL 或 BASE64")


class ABTestCreateRequest(BaseModel):
    """A/B测试创建请求"""
    name: str = Field(..., description="测试名称")
    description: str = Field("", description="测试描述")
    goal: str = Field("conversion", description="优化目标: conversion/branding/engagement")
    variation_count: int = Field(2, ge=2, le=3, description="变体数量 (2-3)")


class ABTestEventRequest(BaseModel):
    """A/B测试事件记录"""
    variation_id: str = Field(..., description="变体ID")
    event_type: str = Field(..., description="事件类型: view/conversion/click")


# ======================================
# 资源管理
# ======================================

@router.get("/assets/files")
async def list_files(limit: int = 50, search: Optional[str] = None):
    """
    获取店铺文件列表
    
    **参数**:
    - `limit`: 返回数量
    - `search`: 搜索关键词 (可选)
    
    **返回**:
    - 图片、视频等资源文件列表
    """
    try:
        files = await asset_manager.get_files(first=limit, query=search)
        
        # 分类统计
        images = [f for f in files if f.get("type") == "image"]
        videos = [f for f in files if f.get("type") == "video"]
        
        return {
            "success": True,
            "message": f"找到 {len(files)} 个文件",
            "data": {
                "files": files,
                "images": images,
                "videos": videos,
                "stats": {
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
            "message": "资源统计",
            "data": stats
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计失败: {str(e)}"
        )


@router.post("/themes/{theme_id}/assets/upload")
async def upload_image_to_theme(theme_id: str, request: ImageUploadRequest):
    """
    上传图片到主题资源目录
    
    **用途**: 上传Hero图片、产品图等资源
    
    **请求示例**:
    ```json
    {
        "filename": "hero-banner.jpg",
        "image_data": "https://example.com/image.jpg",
        "image_type": "URL"
    }
    ```
    
    **返回**:
    - 上传后的文件URL
    """
    try:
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
            "data": {
                "filename": result.get("filename"),
                "url": result.get("url"),
                "cdn_url": f"https://cdn.shopify.com/s/files/1/{request.filename}"
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"上传失败: {str(e)}"
        )


@router.put("/assets/{file_id}/alt")
async def update_image_alt(file_id: str, alt_text: str):
    """
    更新图片Alt文本 (SEO优化)
    
    **用途**: 优化图片SEO，提升搜索排名
    
    **参数**:
    - `alt_text`: 图片描述文本
    """
    try:
        result = await asset_manager.update_file_alt(file_id, alt_text)
        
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
# A/B 测试管理
# ======================================

@router.post("/homepage/ab-test")
async def create_ab_test(request: ABTestCreateRequest):
    """
    创建主页A/B测试
    
    **自动流程**:
    1. 分析当前主页
    2. 基于目标生成变体
    3. 创建测试配置
    
    **请求示例**:
    ```json
    {
        "name": "春季首页优化",
        "description": "测试新版本Hero设计",
        "goal": "conversion",
        "variation_count": 2
    }
    ```
    
    **返回**:
    - 测试ID
    - 变体配置
    - 设置指南
    """
    try:
        # 生成变体
        variations = await ab_test_manager.generate_variations_from_goal(
            goal=request.goal,
            count=request.variation_count
        )
        
        # 创建测试
        result = await ab_test_manager.create_test(
            name=request.name,
            description=request.description,
            variations=variations,
            traffic_split=[50, 50] if request.variation_count == 2 else [34, 33, 33]
        )
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建测试失败: {str(e)}"
        )


@router.get("/homepage/ab-test/{test_id}")
async def get_ab_test(test_id: str):
    """
    获取A/B测试详情
    
    **返回**:
    - 测试配置
    - 当前状态
    - 变体信息
    """
    try:
        # 获取测试结果
        results = await ab_test_manager.get_test_results(test_id)
        
        return results
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取测试失败: {str(e)}"
        )


@router.post("/homepage/ab-test/{test_id}/start")
async def start_ab_test(test_id: str):
    """
    开始A/B测试
    
    **注意**: 需要先在Shopify后台设置好变体主题
    """
    try:
        result = await ab_test_manager.start_test(test_id)
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"启动测试失败: {str(e)}"
        )


@router.post("/homepage/ab-test/{test_id}/event")
async def record_ab_test_event(test_id: str, request: ABTestEventRequest):
    """
    记录A/B测试事件
    
    **用途**: 前端调用，记录用户行为
    
    **事件类型**:
    - `view`: 页面浏览
    - `click`: 点击
    - `conversion`: 转化 (如加购、购买)
    
    **示例**:
    ```json
    {
        "variation_id": "variant_0",
        "event_type": "view"
    }
    ```
    """
    try:
        success = await ab_test_manager.record_event(
            test_id=test_id,
            variation_id=request.variation_id,
            event_type=request.event_type
        )
        
        return {
            "success": success,
            "message": "事件已记录" if success else "记录失败"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录事件失败: {str(e)}"
        )


@router.get("/homepage/ab-test/{test_id}/results")
async def get_ab_test_results(test_id: str):
    """
    获取A/B测试结果分析
    
    **返回**:
    - 各变体数据
    - 转化率对比
    - 获胜者推荐
    """
    try:
        results = await ab_test_manager.get_test_results(test_id)
        return results
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取结果失败: {str(e)}"
        )


@router.post("/homepage/ab-test/{test_id}/apply")
async def apply_ab_test_winner(test_id: str):
    """
    应用获胜变体
    
    **流程**:
    1. 分析所有变体数据
    2. 确定获胜者
    3. 应用获胜配置
    4. 结束测试
    """
    try:
        result = await ab_test_manager.apply_winner(test_id)
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"应用获胜者失败: {str(e)}"
        )


@router.get("/homepage/ab-tests")
async def list_ab_tests():
    """
    列出所有A/B测试
    
    **返回**:
    - 测试列表
    - 状态概览
    """
    try:
        tests = await ab_test_manager.list_tests()
        
        return {
            "success": True,
            "message": f"找到 {len(tests)} 个测试",
            "data": {
                "tests": tests,
                "count": len(tests)
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取测试列表失败: {str(e)}"
        )


# ======================================
# 快捷操作
# ======================================

@router.post("/homepage/upload-and-optimize")
async def upload_image_and_optimize(
    theme_id: str,
    filename: str,
    image_url: str,
    section_type: str = "hero"
):
    """
    上传图片并生成优化后的主页
    
    **一站式操作**:
    1. 上传图片到主题
    2. 生成使用此图片的主页配置
    3. 返回完整方案
    
    **参数**:
    - `theme_id`: 主题ID
    - `filename`: 目标文件名
    - `image_url`: 图片URL
    - `section_type`: 用途 (hero/product/banner)
    """
    try:
        # 1. 上传图片
        upload_result = await asset_manager.upload_image_from_url(
            theme_id=theme_id,
            filename=filename,
            image_url=image_url
        )
        
        if not upload_result.get("success"):
            return {
                "success": False,
                "message": "图片上传失败",
                "data": upload_result.get("errors")
            }
        
        uploaded_url = upload_result.get("url")
        
        # 2. 生成主页配置示例
        config_example = {
            "section_type": section_type,
            "image_url": uploaded_url,
            "recommended_settings": {
                "image-banner": {
                    "image": uploaded_url,
                    "image_overlay_opacity": 40,
                    "image_height": "large"
                }
            }
        }
        
        return {
            "success": True,
            "message": "图片上传完成",
            "data": {
                "upload": upload_result,
                "config_example": config_example,
                "next_steps": [
                    "1. 在主题编辑器中使用此图片",
                    "2. 调整位置和大小",
                    "3. 预览并发布"
                ]
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"操作失败: {str(e)}"
        )
