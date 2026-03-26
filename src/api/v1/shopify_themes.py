"""
Shopify 主题管理 API
管理主题文件、模板和资源
"""
from typing import List, Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from adapters.shopify.theme_manager import theme_manager

router = APIRouter()


# ======================================
# 数据模型
# ======================================

class ThemeResponse(BaseModel):
    """主题响应模型"""
    success: bool
    message: str
    data: Optional[dict] = None


class ThemeFileUpdate(BaseModel):
    """主题文件更新请求"""
    filename: str = Field(..., description="文件名，如 templates/index.json")
    content: str = Field(..., description="文件内容")
    type: str = Field("TEXT", description="内容类型: TEXT, BASE64, URL")


class ThemeFilesUpdateRequest(BaseModel):
    """批量更新主题文件请求"""
    files: List[ThemeFileUpdate] = Field(..., description="文件列表")


class ThemeFilesDeleteRequest(BaseModel):
    """删除主题文件请求"""
    filenames: List[str] = Field(..., description="要删除的文件名列表")


class DuplicateThemeRequest(BaseModel):
    """复制主题请求"""
    new_name: str = Field(..., description="新主题名称")


# ======================================
# 主题列表
# ======================================

@router.get("/themes")
async def get_themes():
    """
    获取所有主题列表
    
    **返回**:
    - 主题ID、名称、角色(MAIN/UNPUBLISHED)
    - 创建和更新时间
    
    **示例**:
    ```json
    {
        "success": true,
        "message": "获取到 3 个主题",
        "data": {
            "themes": [
                {"id": "12345", "name": "Dawn", "role": "MAIN"},
                {"id": "12346", "name": "Dawn-备份", "role": "UNPUBLISHED"}
            ]
        }
    }
    ```
    """
    try:
        themes = await theme_manager.get_themes()
        
        # 分类主题
        main_theme = None
        unpublished = []
        
        for theme in themes:
            if theme.get("role") == "MAIN":
                main_theme = theme
            else:
                unpublished.append(theme)
        
        return {
            "success": True,
            "message": f"获取到 {len(themes)} 个主题",
            "data": {
                "main_theme": main_theme,
                "unpublished_themes": unpublished,
                "all_themes": themes,
                "count": len(themes)
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取主题列表失败: {str(e)}"
        )


@router.get("/themes/{theme_id}")
async def get_theme(theme_id: str):
    """
    获取单个主题详情
    
    **参数**:
    - `theme_id`: 主题ID
    
    **示例**:
    ```
    GET /v1/shopify/themes/12345
    ```
    """
    try:
        theme = await theme_manager.get_theme(theme_id)
        
        if not theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主题不存在"
            )
        
        return {
            "success": True,
            "message": "获取主题成功",
            "data": theme
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取主题失败: {str(e)}"
        )


@router.get("/themes/main/current")
async def get_main_theme():
    """
    获取当前发布的主题
    
    **用途**: 快速获取正在使用的主题信息
    """
    try:
        theme = await theme_manager.get_main_theme()
        
        if not theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有找到主题"
            )
        
        return {
            "success": True,
            "message": "获取当前主题成功",
            "data": theme
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取主题失败: {str(e)}"
        )


# ======================================
# 主题文件管理
# ======================================

@router.get("/themes/{theme_id}/files")
async def get_theme_files(theme_id: str):
    """
    获取主题文件列表
    
    **参数**:
    - `theme_id`: 主题ID
    
    **返回**:
    - 所有模板文件、资源文件
    - 文件名、类型、更新时间
    
    **示例**:
    ```
    GET /v1/shopify/themes/12345/files
    ```
    """
    try:
        files = await theme_manager.get_theme_files(theme_id)
        
        # 按类型分组
        templates = [f for f in files if f["filename"].startswith("templates/")]
        sections = [f for f in files if f["filename"].startswith("sections/")]
        assets = [f for f in files if f["filename"].startswith("assets/")]
        snippets = [f for f in files if f["filename"].startswith("snippets/")]
        layout = [f for f in files if f["filename"].startswith("layout/")]
        config = [f for f in files if f["filename"].startswith("config/")]
        
        return {
            "success": True,
            "message": f"获取到 {len(files)} 个文件",
            "data": {
                "all_files": files,
                "by_type": {
                    "templates": templates,
                    "sections": sections,
                    "assets": assets,
                    "snippets": snippets,
                    "layout": layout,
                    "config": config,
                },
                "count": len(files)
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取主题文件失败: {str(e)}"
        )


@router.get("/themes/{theme_id}/files/content")
async def get_file_content(theme_id: str, filename: str):
    """
    获取单个文件内容
    
    **参数**:
    - `theme_id`: 主题ID
    - `filename`: 文件名，如 `templates/index.json`
    
    **示例**:
    ```
    GET /v1/shopify/themes/12345/files/content?filename=templates/index.json
    ```
    """
    try:
        content = await theme_manager.get_file_content(theme_id, filename)
        
        if content is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"文件 {filename} 不存在"
            )
        
        # 尝试解析JSON
        parsed_content = None
        try:
            parsed_content = json.loads(content)
        except:
            parsed_content = content
        
        return {
            "success": True,
            "message": "获取文件内容成功",
            "data": {
                "filename": filename,
                "content": content,
                "parsed": parsed_content,
                "is_json": parsed_content is not None and isinstance(parsed_content, dict)
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取文件内容失败: {str(e)}"
        )


@router.post("/themes/{theme_id}/files")
async def update_theme_files(theme_id: str, request: ThemeFilesUpdateRequest):
    """
    批量更新主题文件
    
    **用途**: 更新模板、样式、脚本等文件
    
    **请求示例**:
    ```json
    {
        "files": [
            {
                "filename": "templates/index.json",
                "content": "{...}",
                "type": "TEXT"
            },
            {
                "filename": "assets/custom.css",
                "content": "body { color: red; }",
                "type": "TEXT"
            }
        ]
    }
    ```
    
    ⚠️ **警告**: 更新会立即生效，建议先备份！
    """
    try:
        files_data = []
        for file in request.files:
            files_data.append({
                "filename": file.filename,
                "content": file.content,
                "type": file.type
            })
        
        result = await theme_manager.update_files(theme_id, files_data)
        
        if not result.get("success"):
            errors = result.get("errors", [])
            return {
                "success": False,
                "message": f"更新失败: {errors[0].get('message') if errors else '未知错误'}",
                "data": {"errors": errors}
            }
        
        return {
            "success": True,
            "message": f"成功更新 {result.get('count')} 个文件",
            "data": {
                "updated_files": result.get("updated_files"),
                "count": result.get("count")
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新文件失败: {str(e)}"
        )


@router.delete("/themes/{theme_id}/files")
async def delete_theme_files(theme_id: str, request: ThemeFilesDeleteRequest):
    """
    删除主题文件
    
    **用途**: 清理不需要的模板或资源文件
    
    ⚠️ **警告**: 删除后无法恢复！
    """
    try:
        result = await theme_manager.delete_files(theme_id, request.filenames)
        
        if not result.get("success"):
            errors = result.get("errors", [])
            return {
                "success": False,
                "message": f"删除失败: {errors[0].get('message') if errors else '未知错误'}"
            }
        
        return {
            "success": True,
            "message": f"成功删除 {result.get('count')} 个文件",
            "data": {
                "deleted_files": result.get("deleted_files"),
                "count": result.get("count")
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除文件失败: {str(e)}"
        )


# ======================================
# 主题操作
# ======================================

@router.post("/themes/{theme_id}/duplicate")
async def duplicate_theme(theme_id: str, request: DuplicateThemeRequest):
    """
    复制主题 (创建备份)
    
    **用途**: 在修改前创建安全备份
    
    **请求示例**:
    ```json
    {
        "new_name": "Dawn-备份-20260301"
    }
    ```
    
    **建议命名格式**: `{原主题名}-备份-{日期}`
    """
    try:
        new_theme = await theme_manager.duplicate_theme(theme_id, request.new_name)
        
        return {
            "success": True,
            "message": f"主题已复制为: {new_theme.get('name')}",
            "data": new_theme
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"复制主题失败: {str(e)}"
        )


@router.post("/themes/{theme_id}/publish")
async def publish_theme(theme_id: str):
    """
    发布主题 (设置为当前主题)
    
    **用途**: 切换店铺使用的主题
    
    ⚠️ **警告**: 会立即改变店铺外观！
    """
    try:
        await theme_manager.publish_theme(theme_id)
        
        return {
            "success": True,
            "message": "主题已发布",
            "data": {"theme_id": theme_id, "status": "published"}
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"发布主题失败: {str(e)}"
        )


# ======================================
# 主页优化相关
# ======================================

@router.get("/themes/{theme_id}/homepage")
async def get_homepage_template(theme_id: str):
    """
    获取主页模板配置
    
    **用途**: 分析当前主页结构和内容
    
    **支持**:
    - Online Store 2.0 JSON 模板 (templates/index.json)
    - 旧版 Liquid 模板 (templates/index.liquid)
    
    **返回**:
    - 主页模板配置
    - 包含的sections列表
    - 各section配置
    """
    try:
        # 尝试获取 JSON 模板 (Online Store 2.0)
        content = await theme_manager.get_file_content(theme_id, "templates/index.json")
        template_type = "json"
        
        # 如果不存在，尝试获取 Liquid 模板 (旧版)
        if not content:
            content = await theme_manager.get_file_content(theme_id, "templates/index.liquid")
            template_type = "liquid"
        
        if not content:
            # 返回主题信息，但说明没有标准主页
            return {
                "success": True,
                "message": "主题没有标准主页模板",
                "data": {
                    "template_type": "unknown",
                    "template": None,
                    "sections_count": 0,
                    "sections_detail": {},
                    "order": [],
                    "note": "当前主题可能使用自定义主页设置"
                }
            }
        
        # 解析 JSON 模板
        if template_type == "json" and content and content.strip():
            try:
                template = json.loads(content)
            except json.JSONDecodeError:
                return {
                    "success": True,
                    "message": "主页模板JSON格式无效",
                    "data": {
                        "template_type": "invalid_json",
                        "template": content[:500],
                        "sections_count": 0,
                        "sections_detail": {},
                        "order": [],
                        "note": "模板文件存在但内容格式不正确"
                    }
                }
            
            # 获取所有sections的详细信息
            sections_info = {}
            section_files = template.get("sections", {})
            
            for section_id, section_config in section_files.items():
                section_type = section_config.get("type")
                if section_type:
                    # 获取section定义文件
                    section_file = await theme_manager.get_file_content(
                        theme_id, f"sections/{section_type}.liquid"
                    )
                    sections_info[section_id] = {
                        "config": section_config,
                        "type": section_type,
                        "has_liquid_file": section_file is not None
                    }
            
            return {
                "success": True,
                "message": "获取主页模板成功 (Online Store 2.0)",
                "data": {
                    "template_type": "json",
                    "template": template,
                    "sections_count": len(section_files),
                    "sections_detail": sections_info,
                    "order": template.get("order", [])
                }
            }
        
        # Liquid 模板
        else:
            return {
                "success": True,
                "message": "获取主页模板成功 (Legacy Liquid)",
                "data": {
                    "template_type": "liquid",
                    "template": content[:1000] + "..." if len(content) > 1000 else content,
                    "sections_count": 0,
                    "sections_detail": {},
                    "order": [],
                    "note": "旧版Liquid主题，需要手动编辑"
                }
            }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取主页模板失败: {str(e)}"
        )


@router.post("/themes/{theme_id}/homepage/update")
async def update_homepage_template(theme_id: str, template: dict):
    """
    更新主页模板
    
    **用途**: 修改主页结构和内容
    
    **请求示例**:
    ```json
    {
        "sections": {
            "hero": {"type": "image-banner", "settings": {...}},
            "featured_products": {"type": "featured-collection", "settings": {...}}
        },
        "order": ["hero", "featured_products"]
    }
    ```
    
    ⚠️ **警告**: 更新会立即影响线上店铺！
    """
    try:
        # 更新index.json
        content = json.dumps(template, indent=2, ensure_ascii=False)
        
        result = await theme_manager.update_files(theme_id, [{
            "filename": "templates/index.json",
            "content": content,
            "type": "TEXT"
        }])
        
        if not result.get("success"):
            return {
                "success": False,
                "message": "更新主页模板失败",
                "data": result.get("errors")
            }
        
        return {
            "success": True,
            "message": "主页模板已更新",
            "data": {
                "updated_files": result.get("updated_files"),
                "sections_count": len(template.get("sections", {}))
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新主页模板失败: {str(e)}"
        )


# ======================================
# 快捷操作
# ======================================

@router.post("/homepage/backup-and-edit")
async def backup_and_edit_homepage():
    """
    准备编辑主页
    
    **工作流程**:
    1. 获取当前主题
    2. 获取当前主页配置
    3. 返回编辑建议
    
    **注意**: 
    - Shopify API 不直接支持主题自动备份
    - 建议在编辑前在 Shopify 后台手动复制主题
    
    **用途**: 安全地开始主页优化
    """
    try:
        # 1. 获取当前主题
        main_theme = await theme_manager.get_main_theme()
        if not main_theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有找到当前主题"
            )
        
        theme_id = main_theme["id"]
        theme_name = main_theme["name"]
        
        # 2. 获取当前主页配置
        homepage_content = await theme_manager.get_file_content(theme_id, "templates/index.json")
        homepage_liquid = await theme_manager.get_file_content(theme_id, "templates/index.liquid")
        
        # 3. 返回信息和建议
        return {
            "success": True,
            "message": "准备完成，可以开始编辑",
            "data": {
                "current_theme": main_theme,
                "backup_note": "请在 Shopify 后台手动复制主题作为备份",
                "backup_instructions": [
                    "1. 登录 Shopify 后台",
                    "2. 进入 在线商店 > 主题",
                    f"3. 找到主题 '{theme_name}'",
                    "4. 点击 操作 > 复制",
                    "5. 重命名为: 备份-2026-03-01"
                ],
                "homepage_type": "json" if homepage_content else ("liquid" if homepage_liquid else "unknown"),
                "has_json_template": homepage_content is not None,
                "has_liquid_template": homepage_liquid is not None,
                "can_edit": homepage_content is not None,
                "theme_id": theme_id
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"准备失败: {str(e)}"
        )


# 导入datetime用于备份命名
from datetime import datetime
import json
