"""
Shopify GraphQL API 路由
基于Shopify GraphQL Admin API 2024-10+

注意: REST API已标记为Legacy，2025年2月1日后关键端点将停止工作
文档: https://shopify.dev/docs/api/admin-graphql
"""
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from adapters.shopify.graphql_client import shopify_gql_client
from models.schemas import OrderListResponse

router = APIRouter()


# ======================================
# 数据模型
# ======================================

class ProductCreate(BaseModel):
    """创建商品请求模型"""
    title: str = Field(..., description="商品标题")
    description: str = Field("", description="商品描述(HTML)")
    vendor: str = Field("", description="供应商/品牌")
    product_type: str = Field("", description="商品类型")
    tags: List[str] = Field([], description="标签列表")


class ProductUpdate(BaseModel):
    """更新商品请求模型"""
    title: Optional[str] = Field(None, description="商品标题")
    description: Optional[str] = Field(None, description="商品描述(HTML)")
    vendor: Optional[str] = Field(None, description="供应商/品牌")
    product_type: Optional[str] = Field(None, description="商品类型")
    tags: Optional[List[str]] = Field(None, description="标签列表")


class PageCreate(BaseModel):
    """创建页面请求模型"""
    title: str = Field(..., description="页面标题")
    body: str = Field(..., description="页面内容(HTML)")
    handle: Optional[str] = Field(None, description="页面URL别名")
    template_suffix: Optional[str] = Field(None, description="页面模板后缀")


class PageUpdate(BaseModel):
    """更新页面请求模型"""
    title: Optional[str] = Field(None, description="页面标题")
    body: Optional[str] = Field(None, description="页面内容(HTML)")
    handle: Optional[str] = Field(None, description="页面URL别名")


class ArticleCreate(BaseModel):
    """创建博客文章请求模型"""
    blog_id: str = Field(..., description="博客ID")
    title: str = Field(..., description="文章标题")
    content: str = Field(..., description="文章内容(HTML)")
    author: str = Field("AI Assistant", description="作者名称")


class InventoryUpdate(BaseModel):
    """更新库存请求模型"""
    inventory_item_id: str = Field(..., description="库存项ID")
    location_id: str = Field(..., description="仓库/位置ID")
    available: int = Field(..., ge=0, description="可用库存数量")


# ======================================
# 店铺信息
# ======================================

@router.get("/store/info")
async def get_store_info():
    """
    获取店铺基本信息
    """
    try:
        shop_info = await shopify_gql_client.get_shop_info()
        
        return {
            "success": True,
            "data": {
                "platform": "shopify",
                "shop_id": shop_info.get("id"),
                "name": shop_info.get("name"),
                "domain": shop_info.get("domain"),
                "myshopify_domain": shop_info.get("myshopify_domain"),
                "email": shop_info.get("email"),
                "currency": shop_info.get("currency"),
                "timezone": shop_info.get("timezone"),
                "plan_name": shop_info.get("plan_name"),
                "created_at": shop_info.get("created_at"),
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取店铺信息失败: {str(e)}"
        )


# ======================================
# 订单管理
# ======================================

@router.get("/orders", response_model=OrderListResponse)
async def get_orders(
    limit: int = Query(10, ge=1, le=50, description="返回数量限制"),
):
    """
    获取订单列表
    
    - **limit**: 返回数量（1-50）
    """
    try:
        orders = await shopify_gql_client.get_orders(first=limit)
        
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


# ======================================
# 产品管理
# ======================================

@router.get("/products")
async def get_products(
    limit: int = Query(10, ge=1, le=50, description="返回数量限制"),
):
    """
    获取产品列表
    
    - **limit**: 返回数量（1-50）
    """
    try:
        products = await shopify_gql_client.get_products(first=limit)
        
        return {
            "success": True,
            "message": f"获取到 {len(products)} 个产品",
            "data": products,
            "total": len(products),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取产品失败: {str(e)}"
        )


@router.post("/products")
async def create_product(product: ProductCreate):
    """
    创建新产品
    
    **请求示例**:
    ```json
    {
        "title": "AI生成的商品标题",
        "description": "<p>AI生成的商品描述...</p>",
        "vendor": "NEWQZ",
        "product_type": "家居装饰",
        "tags": ["AI生成", "文创", "热销"]
    }
    ```
    """
    try:
        result = await shopify_gql_client.create_product(
            title=product.title,
            description=product.description,
            vendor=product.vendor,
            product_type=product.product_type,
            tags=product.tags,
        )
        
        return {
            "success": True,
            "message": "商品创建成功",
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建商品失败: {str(e)}"
        )


@router.put("/products/{product_id}")
async def update_product(product_id: str, product: ProductUpdate):
    """
    更新产品信息
    
    **请求示例**:
    ```json
    {
        "title": "优化后的标题（灵犀AI生成）",
        "description": "<p>优化后的描述...</p>",
        "tags": ["AI优化", "SEO关键词"]
    }
    ```
    """
    try:
        result = await shopify_gql_client.update_product(
            product_id=product_id,
            title=product.title,
            description=product.description,
            vendor=product.vendor,
            product_type=product.product_type,
            tags=product.tags,
        )
        
        return {
            "success": True,
            "message": "商品更新成功",
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新商品失败: {str(e)}"
        )


@router.delete("/products/{product_id}")
async def delete_product(product_id: str):
    """
    删除产品
    
    ⚠️ **警告**: 删除后无法恢复，请谨慎操作！
    """
    try:
        success = await shopify_gql_client.delete_product(product_id)
        
        if success:
            return {
                "success": True,
                "message": f"商品 {product_id} 已删除"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="删除商品失败"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除商品失败: {str(e)}"
        )


# ======================================
# 内容管理 - Pages (新增功能)
# ======================================

@router.get("/pages")
async def get_pages(
    limit: int = Query(10, ge=1, le=50, description="返回数量限制"),
):
    """
    获取自定义页面列表
    
    用途: 查看所有自定义页面（About Us、Contact等）
    """
    try:
        pages = await shopify_gql_client.get_pages(first=limit)
        
        return {
            "success": True,
            "message": f"获取到 {len(pages)} 个页面",
            "data": pages,
            "total": len(pages),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取页面列表失败: {str(e)}"
        )


@router.post("/pages")
async def create_page(page: PageCreate):
    """
    创建自定义页面
    
    **请求示例**:
    ```json
    {
        "title": "品牌故事（灵犀AI生成）",
        "body": "<h1>我们的故事</h1><p>AI生成的品牌故事...</p>",
        "handle": "brand-story",
        "template_suffix": "page"
    }
    ```
    
    **用途**: 
    - 灵犀AI生成品牌故事页面
    - 自动生成营销活动页面
    - 创建SEO优化的内容页面
    """
    try:
        result = await shopify_gql_client.create_page(
            title=page.title,
            body=page.body,
            handle=page.handle,
            template_suffix=page.template_suffix,
        )
        
        return {
            "success": True,
            "message": "页面创建成功",
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建页面失败: {str(e)}"
        )


@router.put("/pages/{page_id}")
async def update_page(page_id: str, page: PageUpdate):
    """
    更新自定义页面
    
    **用途**: AI优化现有页面内容
    """
    try:
        result = await shopify_gql_client.update_page(
            page_id=page_id,
            title=page.title,
            body=page.body,
            handle=page.handle,
        )
        
        return {
            "success": True,
            "message": "页面更新成功",
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新页面失败: {str(e)}"
        )


# ======================================
# 博客管理 - Articles (新增功能)
# ======================================

@router.get("/blogs")
async def get_blogs(
    limit: int = Query(10, ge=1, le=50, description="返回数量限制"),
):
    """
    获取博客列表
    
    用途: 查看所有可用的博客（用于发布文章）
    """
    try:
        blogs = await shopify_gql_client.get_blogs(first=limit)
        
        return {
            "success": True,
            "message": f"获取到 {len(blogs)} 个博客",
            "data": blogs,
            "total": len(blogs),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取博客列表失败: {str(e)}"
        )


@router.post("/articles")
async def create_article(article: ArticleCreate):
    """
    创建博客文章
    
    **请求示例**:
    ```json
    {
        "blog_id": "12345678",
        "title": "2024年文创产品趋势分析（灵犀AI生成）",
        "content": "<p>AI生成的深度分析文章...</p>",
        "author": "AI Assistant"
    }
    ```
    
    **用途**:
    - 灵犀AI生成SEO博客内容
    - 自动发布产品相关的营销文章
    - 建立内容营销矩阵
    """
    try:
        result = await shopify_gql_client.create_article(
            blog_id=article.blog_id,
            title=article.title,
            content=article.content,
            author=article.author,
        )
        
        return {
            "success": True,
            "message": "文章创建成功",
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建文章失败: {str(e)}"
        )


# ======================================
# 库存管理
# ======================================

@router.post("/inventory/update")
async def update_inventory(inventory: InventoryUpdate):
    """
    更新商品库存
    
    **请求示例**:
    ```json
    {
        "inventory_item_id": "1234567890",
        "location_id": "9876543210",
        "available": 100
    }
    ```
    """
    try:
        result = await shopify_gql_client.update_inventory(
            inventory_item_id=inventory.inventory_item_id,
            location_id=inventory.location_id,
            available=inventory.available,
        )
        
        return {
            "success": True,
            "message": "库存更新成功",
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新库存失败: {str(e)}"
        )


# ======================================
# GraphQL API信息
# ======================================

@router.get("/graphql/info")
async def get_graphql_info():
    """
    获取GraphQL API信息
    """
    return {
        "success": True,
        "data": {
            "api_type": "GraphQL Admin API",
            "version": "2024-10",
            "shop_url": shopify_gql_client.shop_url,
            "features": [
                "Products (CRUD)",
                "Orders (Read)",
                "Pages (CRUD) - 新增",
                "Articles/Blogs (CRUD) - 新增",
                "Inventory (Update)",
            ],
            "note": "REST API已弃用，2025年2月1日后停止支持",
        }
    }
