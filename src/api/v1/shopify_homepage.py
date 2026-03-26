"""
Shopify 主页优化 API
提供主页分析、优化建议和内容生成功能
"""
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from adapters.shopify.homepage_optimizer import homepage_optimizer
from adapters.shopify.theme_manager import theme_manager

router = APIRouter()


# ======================================
# 数据模型
# ======================================

class OptimizeRequest(BaseModel):
    """主页优化请求"""
    optimization_goal: str = Field("conversion", description="优化目标: conversion/branding/engagement")
    style_preference: Optional[str] = Field(None, description="风格偏好: minimal/modern/luxury/playful")


class ContentGenerateRequest(BaseModel):
    """内容生成请求"""
    section_type: str = Field(..., description="区块类型 (hero/product/testimonial)")
    context: Optional[dict] = Field(None, description="上下文信息")


class PreviewResponse(BaseModel):
    """预览响应"""
    success: bool
    message: str
    data: Optional[dict] = None


# ======================================
# 主页分析
# ======================================

@router.get("/homepage/analyze")
async def analyze_homepage():
    """
    分析当前主页配置
    
    **返回**:
    - 主页评分 (0-100)
    - 存在的问题
    - 优化建议
    - 统计信息
    
    **示例响应**:
    ```json
    {
        "success": true,
        "score": 75,
        "stats": {
            "total_sections": 5,
            "hero_sections": 1,
            "product_sections": 2,
            "cta_count": 3
        },
        "issues": ["缺少社交证明区块"],
        "suggestions": [...]
    }
    ```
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
        
        # 分析主页
        result = await homepage_optimizer.analyze_homepage(theme_id)
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"分析主页失败: {str(e)}"
        )


# ======================================
# 优化方案生成
# ======================================

@router.post("/homepage/optimize")
async def generate_optimization(request: OptimizeRequest):
    """
    生成主页优化方案
    
    **请求参数**:
    - `optimization_goal`: 优化目标
      - `conversion`: 转化率优化 (默认)
      - `branding`: 品牌形象
      - `engagement`: 用户互动
    - `style_preference`: 风格偏好 (可选)
      - `minimal`: 极简
      - `modern`: 现代
      - `luxury`: 奢华
      - `playful`: 活泼
    
    **请求示例**:
    ```json
    {
        "optimization_goal": "conversion",
        "style_preference": "modern"
    }
    ```
    
    **返回**:
    - 优化后的主页配置
    - 变更说明
    - 预览建议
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
        
        # 生成优化方案
        result = await homepage_optimizer.generate_optimized_homepage(
            theme_id=theme_id,
            optimization_goal=request.optimization_goal,
            style_preference=request.style_preference
        )
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成优化方案失败: {str(e)}"
        )


@router.post("/homepage/preview")
async def preview_optimization(request: OptimizeRequest):
    """
    预览优化效果 (不实际应用)
    
    **用途**: 在应用前查看优化效果
    
    **返回**:
    - 优化后的配置
    - 对比当前配置的差异
    - 建议的预览步骤
    """
    try:
        # 获取当前主题和配置
        main_theme = await theme_manager.get_main_theme()
        if not main_theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有找到当前主题"
            )
        
        theme_id = main_theme["id"]
        
        # 获取当前配置
        current_content = await theme_manager.get_file_content(theme_id, "templates/index.json")
        current_template = {}
        if current_content:
            import json
            try:
                current_template = json.loads(current_content)
            except:
                pass
        
        # 生成优化方案
        result = await homepage_optimizer.generate_optimized_homepage(
            theme_id=theme_id,
            optimization_goal=request.optimization_goal,
            style_preference=request.style_preference
        )
        
        if not result.get("success"):
            return result
        
        # 添加对比信息
        optimized = result.get("data", {}).get("optimized_template", {})
        
        comparison = {
            "current_sections": len(current_template.get("sections", {})),
            "optimized_sections": len(optimized.get("sections", {})),
            "section_changes": len(optimized.get("sections", {})) - len(current_template.get("sections", {})),
        }
        
        result["data"]["comparison"] = comparison
        result["data"]["preview_steps"] = [
            "1. 点击'应用优化'按钮",
            "2. 在Shopify后台预览效果",
            "3. 根据需要微调配置",
            "4. 确认后发布到线上"
        ]
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"预览优化失败: {str(e)}"
        )


# ======================================
# SEO 优化
# ======================================

@router.get("/homepage/seo")
async def analyze_seo():
    """
    分析主页SEO并提供优化建议
    
    **返回**:
    - 当前标题和描述
    - SEO评分
    - 优化建议
    - 检查清单
    """
    try:
        # 这里可以集成实际的SEO分析
        # 目前返回标准建议
        result = homepage_optimizer.generate_seo_recommendations()
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"SEO分析失败: {str(e)}"
        )


@router.post("/homepage/seo/update")
async def update_seo(title: Optional[str] = None, description: Optional[str] = None):
    """
    更新主页SEO信息
    
    **参数**:
    - `title`: 新标题
    - `description`: 新描述
    
    **用途**: 快速更新SEO元数据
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
        
        # 获取当前模板
        content = await theme_manager.get_file_content(theme_id, "templates/index.json")
        if not content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主页模板不存在"
            )
        
        import json
        template = json.loads(content)
        
        # 更新SEO信息 (需要在schema中设置)
        # 注意：Shopify 2.0主题的SEO通常在设置中，不是模板文件
        
        return {
            "success": True,
            "message": "SEO信息更新建议已生成",
            "data": {
                "suggested_title": title,
                "suggested_description": description,
                "note": "请在Shopify后台 > 在线商店 > 偏好设置 中更新SEO信息",
                "instructions": [
                    "1. 登录 Shopify 后台",
                    "2. 进入 在线商店 > 偏好设置",
                    "3. 更新主页标题",
                    "4. 更新主页元描述",
                    "5. 保存更改"
                ]
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新SEO失败: {str(e)}"
        )


# ======================================
# 内容生成 (灵犀集成)
# ======================================

@router.post("/homepage/generate-content")
async def generate_content(request: ContentGenerateRequest):
    """
    生成区块内容 (灵犀AI集成)
    
    **参数**:
    - `section_type`: 区块类型 (hero/product/testimonial)
    - `context`: 上下文信息 (产品信息、品牌信息等)
    
    **请求示例**:
    ```json
    {
        "section_type": "hero",
        "context": {
            "products": ["文创水杯", "手账本"],
            "target_audience": "年轻白领",
            "promotion": "春季新品上市"
        }
    }
    ```
    
    **返回**:
    - AI生成的内容
    - 多个备选方案
    """
    try:
        # 模拟灵犀AI生成内容
        # 实际集成时调用灵犀API
        
        content_variants = []
        
        if request.section_type == "hero":
            content_variants = [
                {
                    "title": "发现生活美学，从一件好物开始",
                    "subtitle": "精选全球文创设计，为您的生活增添独特品味",
                    "cta": "探索新品"
                },
                {
                    "title": "2000+设计师的选择",
                    "subtitle": "限时优惠，新用户首单立享9折",
                    "cta": "立即选购"
                },
                {
                    "title": "匠心文创，品质生活",
                    "subtitle": "每一件产品都经过精心挑选，只为更好的你",
                    "cta": "查看推荐"
                }
            ]
        
        elif request.section_type == "product":
            content_variants = [
                {
                    "title": "本周热销",
                    "subtitle": "深受喜爱的精选好物"
                },
                {
                    "title": "新品上市",
                    "subtitle": "探索最新创意产品"
                },
                {
                    "title": "限量特供",
                    "subtitle": "独家设计，手慢无"
                }
            ]
        
        elif request.section_type == "testimonial":
            content_variants = [
                {
                    "title": "客户好评",
                    "reviews": [
                        {"title": "品质超赞", "text": "收到产品很惊喜，包装精美！"},
                        {"title": "物流神速", "text": "下单第二天就收到了！"},
                        {"title": "服务贴心", "text": "客服非常耐心，解答很详细"}
                    ]
                }
            ]
        
        return {
            "success": True,
            "message": f"生成 {len(content_variants)} 个内容方案",
            "data": {
                "section_type": request.section_type,
                "variants": content_variants,
                "note": "这些是AI生成的建议内容，您可以选择使用或修改"
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成内容失败: {str(e)}"
        )


# ======================================
# 快捷操作
# ======================================

@router.post("/homepage/quick-optimize")
async def quick_optimize():
    """
    一键快速优化主页
    
    **工作流程**:
    1. 分析当前主页
    2. 生成优化方案 (默认转化率优化)
    3. 应用优化 (更新模板)
    
    ⚠️ **警告**: 会立即更新线上主页！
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
        
        # 1. 分析
        analysis = await homepage_optimizer.analyze_homepage(theme_id)
        current_score = analysis.get("score", 0)
        
        # 2. 生成优化方案
        optimization = await homepage_optimizer.generate_optimized_homepage(
            theme_id=theme_id,
            optimization_goal="conversion"
        )
        
        if not optimization.get("success"):
            return optimization
        
        # 3. 应用优化
        new_template = optimization.get("data", {}).get("optimized_template", {})
        
        import json
        result = await theme_manager.update_files(theme_id, [{
            "filename": "templates/index.json",
            "content": json.dumps(new_template, indent=2, ensure_ascii=False),
            "type": "TEXT"
        }])
        
        if not result.get("success"):
            return {
                "success": False,
                "message": "应用优化失败",
                "data": result.get("errors")
            }
        
        return {
            "success": True,
            "message": "主页优化已应用",
            "data": {
                "previous_score": current_score,
                "changes": optimization.get("data", {}).get("changes", []),
                "updated_files": result.get("updated_files"),
                "note": "请访问店铺查看效果"
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"快速优化失败: {str(e)}"
        )


# ======================================
# 区块管理
# ======================================

@router.get("/homepage/sections/types")
async def get_section_types():
    """
    获取可用的区块类型
    
    **返回**: 支持的区块类型列表及说明
    """
    return {
        "success": True,
        "message": "支持的区块类型",
        "data": {
            "hero_sections": [
                {"type": "image-banner", "name": "图片横幅", "use_case": "首屏展示"},
                {"type": "slideshow", "name": "幻灯片", "use_case": "多张图片轮播"},
                {"type": "video", "name": "视频", "use_case": "品牌视频展示"}
            ],
            "product_sections": [
                {"type": "featured-collection", "name": "精选集合", "use_case": "展示产品系列"},
                {"type": "product-grid", "name": "产品网格", "use_case": "产品列表展示"},
                {"type": "collection-list", "name": "集合列表", "use_case": "多个集合展示"}
            ],
            "content_sections": [
                {"type": "rich-text", "name": "富文本", "use_case": "品牌故事/说明"},
                {"type": "multicolumn", "name": "多列", "use_case": "特色/优势展示"},
                {"type": "collage", "name": "拼贴", "use_case": "图文混排"}
            ],
            "trust_sections": [
                {"type": "testimonials", "name": "客户评价", "use_case": "展示好评"},
                {"type": "trust-badges", "name": "信任标识", "use_case": "安全/保障标识"}
            ],
            "engagement_sections": [
                {"type": "newsletter", "name": "邮件订阅", "use_case": "收集邮箱"},
                {"type": "contact-form", "name": "联系表单", "use_case": "客户咨询"}
            ]
        }
    }


@router.post("/homepage/sections/reorder")
async def reorder_sections(order: list):
    """
    重新排序主页区块
    
    **请求**:
    ```json
    ["hero_1", "collection_2", "testimonials_3"]
    ```
    
    **用途**: 调整区块展示顺序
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
        
        # 获取当前模板
        content = await theme_manager.get_file_content(theme_id, "templates/index.json")
        if not content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主页模板不存在"
            )
        
        import json
        template = json.loads(content)
        
        # 更新顺序
        template["order"] = order
        
        # 保存
        result = await theme_manager.update_files(theme_id, [{
            "filename": "templates/index.json",
            "content": json.dumps(template, indent=2, ensure_ascii=False),
            "type": "TEXT"
        }])
        
        if not result.get("success"):
            return {
                "success": False,
                "message": "排序失败",
                "data": result.get("errors")
            }
        
        return {
            "success": True,
            "message": "区块顺序已更新",
            "data": {"new_order": order}
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"排序失败: {str(e)}"
        )
