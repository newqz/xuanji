"""
Shopify 商品编辑路由
"""
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from adapters.shopify.admin_api import shopify_client

router = APIRouter()


# ======================================
# 数据模型
# ======================================

class ProductCreate(BaseModel):
    """创建商品请求模型"""
    title: str = Field(..., description="商品标题")
    body_html: Optional[str] = Field(None, description="商品描述(HTML)")
    vendor: Optional[str] = Field(None, description="供应商/品牌")
    product_type: Optional[str] = Field(None, description="商品类型")
    tags: Optional[str] = Field(None, description="标签，逗号分隔")
    variants: Optional[list] = Field(None, description="变体列表")
    images: Optional[list] = Field(None, description="图片列表")


class ProductUpdate(BaseModel):
    """更新商品请求模型"""
    title: Optional[str] = Field(None, description="商品标题")
    body_html: Optional[str] = Field(None, description="商品描述(HTML)")
    vendor: Optional[str] = Field(None, description="供应商/品牌")
    product_type: Optional[str] = Field(None, description="商品类型")
    tags: Optional[str] = Field(None, description="标签，逗号分隔")


class InventoryUpdate(BaseModel):
    """更新库存请求模型"""
    inventory_item_id: int = Field(..., description="库存项ID")
    location_id: int = Field(..., description="仓库/门店ID")
    available: int = Field(..., ge=0, description="可用库存数量")


class PageCreate(BaseModel):
    """创建页面请求模型"""
    title: str = Field(..., description="页面标题")
    body_html: str = Field(..., description="页面内容(HTML)")
    handle: Optional[str] = Field(None, description="页面URL别名")
    template_suffix: Optional[str] = Field(None, description="页面模板")


# ======================================
# 商品管理接口
# ======================================

@router.post("/products")
async def create_product(product: ProductCreate):
    """
    创建新商品
    
    **请求示例**:
    ```json
    {
        "title": "AI生成的商品标题",
        "body_html": "<p>AI生成的商品描述...</p>",
        "vendor": "NEWQZ",
        "product_type": "家居装饰",
        "tags": "AI生成,文创,热销"
    }
    ```
    """
    try:
        result = await shopify_client.create_product(product.dict(exclude_none=True))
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


@router.get("/products/{product_id}")
async def get_product(product_id: int):
    """
    获取商品详情
    
    - **product_id**: Shopify商品ID
    """
    try:
        product = await shopify_client.get_product(product_id)
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"商品 {product_id} 不存在"
            )
        
        return {
            "success": True,
            "data": product
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取商品失败: {str(e)}"
        )


@router.put("/products/{product_id}")
async def update_product(product_id: int, product: ProductUpdate):
    """
    更新商品信息
    
    **请求示例**:
    ```json
    {
        "title": "优化后的标题（灵犀AI生成）",
        "body_html": "<p>优化后的描述...</p>",
        "tags": "AI优化,SEO关键词"
    }
    ```
    
    **适用场景**:
    - 灵犀AI生成优化后的商品文案
    - 批量更新商品标签
    - 修改供应商信息
    """
    try:
        result = await shopify_client.update_product(
            product_id, 
            product.dict(exclude_none=True)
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
async def delete_product(product_id: int):
    """
    删除商品
    
    ⚠️ **警告**: 删除后无法恢复，请谨慎操作！
    
    - **product_id**: Shopify商品ID
    """
    try:
        success = await shopify_client.delete_product(product_id)
        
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
# 库存管理接口
# ======================================

@router.post("/inventory/update")
async def update_inventory(inventory: InventoryUpdate):
    """
    更新商品库存
    
    **请求示例**:
    ```json
    {
        "inventory_item_id": 1234567890,
        "location_id": 9876543210,
        "available": 100
    }
    ```
    
    **适用场景**:
    - 销售后自动扣减库存
    - 补货后更新库存数量
    - 多仓库库存同步
    """
    try:
        result = await shopify_client.update_inventory(
            inventory.inventory_item_id,
            inventory.location_id,
            inventory.available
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
# 页面管理接口
# ======================================

@router.post("/pages")
async def create_page(page: PageCreate):
    """
    创建自定义页面
    
    **请求示例**:
    ```json
    {
        "title": "品牌故事（灵犀AI生成）",
        "body_html": "<h1>我们的故事</h1><p>AI生成的品牌故事...</p>",
        "handle": "brand-story",
        "template_suffix": "page"
    }
    ```
    
    **适用场景**:
    - 灵犀AI生成品牌故事页面
    - 自动生成营销活动页面
    - 创建SEO优化的内容页面
    """
    try:
        result = await shopify_client.create_page(page.dict(exclude_none=True))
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


@router.get("/pages")
async def get_pages():
    """
    获取自定义页面列表
    """
    try:
        headers = shopify_client._get_headers()
        import httpx
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{shopify_client.base_url}/pages.json",
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
            
            return {
                "success": True,
                "data": data.get("pages", [])
            }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取页面列表失败: {str(e)}"
        )
