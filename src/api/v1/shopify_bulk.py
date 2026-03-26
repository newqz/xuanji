"""
Shopify Bulk Operations API 路由
提供高效的大数据量查询接口
"""
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from adapters.shopify.bulk_operations import shopify_bulk

router = APIRouter()


class BulkQueryResponse(BaseModel):
    """批量查询响应模型"""
    success: bool
    message: str
    data: list = Field(default_factory=list)
    total: int = 0
    execution_time: Optional[float] = None


class ProgressResponse(BaseModel):
    """进度查询响应"""
    success: bool
    status: str
    object_count: int = 0
    file_size: Optional[int] = None
    percent: int = 0


# ======================================
# 产品批量操作
# ======================================

@router.get("/products", response_model=BulkQueryResponse)
async def get_all_products_bulk(
    include_variants: bool = Query(True, description="包含变体信息"),
    include_images: bool = Query(False, description="包含图片信息"),
    max_wait: int = Query(600, ge=10, le=3600, description="最大等待时间(秒)"),
):
    """
    批量获取所有产品
    
    **效率对比**:
    - 常规API: 1000产品 ≈ 20次请求, 10-20秒
    - Bulk Operations: 1000产品 ≈ 1次请求, 2-5秒
    
    **推荐场景**:
    - 灵犀AI全店产品分析
    - 数据备份/导出
    - 库存盘点
    
    **示例**:
    ```
    GET /v1/shopify/bulk/products?include_variants=true&include_images=true
    ```
    """
    import time
    start_time = time.time()
    
    try:
        products = await shopify_bulk.get_all_products(
            include_variants=include_variants,
            include_images=include_images,
        )
        
        execution_time = time.time() - start_time
        
        return BulkQueryResponse(
            success=True,
            message=f"成功获取 {len(products)} 个产品",
            data=products,
            total=len(products),
            execution_time=round(execution_time, 2)
        )
    
    except TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="批量操作超时，请稍后重试"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量查询失败: {str(e)}"
        )


# ======================================
# 订单批量操作
# ======================================

@router.get("/orders", response_model=BulkQueryResponse)
async def get_all_orders_bulk(
    start_date: Optional[str] = Query(None, description="开始日期 (ISO 8601格式)"),
    end_date: Optional[str] = Query(None, description="结束日期 (ISO 8601格式)"),
    max_wait: int = Query(600, ge=10, le=3600, description="最大等待时间(秒)"),
):
    """
    批量获取所有订单
    
    **推荐场景**:
    - 销售数据分析
    - 财务报表生成
    - 客户行为分析
    
    **示例**:
    ```
    GET /v1/shopify/bulk/orders?start_date=2024-01-01&end_date=2024-12-31
    ```
    """
    from datetime import datetime
    import time
    
    start_time = time.time()
    
    try:
        # 解析日期
        start_dt = None
        end_dt = None
        
        if start_date:
            start_dt = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
        if end_date:
            end_dt = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
        
        orders = await shopify_bulk.get_all_orders(
            start_date=start_dt,
            end_date=end_dt,
        )
        
        execution_time = time.time() - start_time
        
        return BulkQueryResponse(
            success=True,
            message=f"成功获取 {len(orders)} 个订单",
            data=orders,
            total=len(orders),
            execution_time=round(execution_time, 2)
        )
    
    except TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="批量操作超时，请稍后重试"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量查询失败: {str(e)}"
        )


# ======================================
# 客户批量操作
# ======================================

@router.get("/customers", response_model=BulkQueryResponse)
async def get_all_customers_bulk(
    max_wait: int = Query(600, ge=10, le=3600, description="最大等待时间(秒)"),
):
    """
    批量获取所有客户
    
    **推荐场景**:
    - 客户数据分析
    - 邮件营销列表导出
    - CRM数据同步
    
    **示例**:
    ```
    GET /v1/shopify/bulk/customers
    ```
    """
    import time
    start_time = time.time()
    
    try:
        customers = await shopify_bulk.get_all_customers()
        
        execution_time = time.time() - start_time
        
        return BulkQueryResponse(
            success=True,
            message=f"成功获取 {len(customers)} 个客户",
            data=customers,
            total=len(customers),
            execution_time=round(execution_time, 2)
        )
    
    except TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="批量操作超时，请稍后重试"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量查询失败: {str(e)}"
        )


# ======================================
# 自定义批量查询
# ======================================

class CustomBulkQuery(BaseModel):
    """自定义批量查询请求"""
    query: str = Field(..., description="GraphQL查询语句", min_length=10)
    max_wait: int = Field(600, ge=10, le=3600, description="最大等待时间(秒)")


@router.post("/query", response_model=BulkQueryResponse)
async def run_custom_bulk_query(request: CustomBulkQuery):
    """
    运行自定义批量查询
    
    **用途**: 高级用户可以执行自定义GraphQL批量查询
    
    **示例**:
    ```json
    {
        "query": "{ products { edges { node { id title } } } }",
        "max_wait": 300
    }
    ```
    
    ⚠️ **注意**: 仅支持查询操作，不支持mutation
    """
    import time
    start_time = time.time()
    
    # 安全检查：不允许mutation
    if "mutation" in request.query.lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="批量操作仅支持查询(query)，不支持变更(mutation)"
        )
    
    try:
        results = await shopify_bulk.run_query(
            request.query,
            max_wait_time=request.max_wait
        )
        
        execution_time = time.time() - start_time
        
        return BulkQueryResponse(
            success=True,
            message=f"查询成功，返回 {len(results)} 条记录",
            data=results,
            total=len(results),
            execution_time=round(execution_time, 2)
        )
    
    except TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="批量操作超时"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )


# ======================================
# 操作管理
# ======================================

@router.get("/status", response_model=ProgressResponse)
async def get_bulk_operation_status():
    """
    获取当前批量操作状态
    
    用于查询正在进行的批量操作进度
    """
    try:
        status_info = await shopify_bulk._get_operation_status("")
        
        # 计算进度百分比
        percent = 0
        if status_info.get("status") == "COMPLETED":
            percent = 100
        elif status_info.get("objectCount", 0) > 0:
            percent = 50  # 粗略估计
        
        return ProgressResponse(
            success=True,
            status=status_info.get("status", "UNKNOWN"),
            object_count=status_info.get("objectCount", 0),
            file_size=status_info.get("fileSize"),
            percent=percent
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取状态失败: {str(e)}"
        )


@router.post("/cancel")
async def cancel_bulk_operation():
    """
    取消当前运行的批量操作
    
    用于中止长时间运行的批量查询
    """
    try:
        success = await shopify_bulk.cancel_current_operation()
        
        if success:
            return {
                "success": True,
                "message": "批量操作已取消"
            }
        else:
            return {
                "success": False,
                "message": "没有正在运行的批量操作"
            }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"取消操作失败: {str(e)}"
        )


# ======================================
# API信息
# ======================================

@router.get("/info")
async def get_bulk_operations_info():
    """
    获取Bulk Operations信息
    
    展示功能说明和限制
    """
    return {
        "success": True,
        "data": {
            "api_version": "2025-01",
            "features": [
                "批量产品查询",
                "批量订单查询",
                "批量客户查询",
                "自定义GraphQL查询",
            ],
            "limits": {
                "max_wait_time": "600秒 (10分钟)",
                "concurrent_operations": "每个店铺1个",
                "result_format": "JSONL",
                "supports": "仅查询(query)，不支持mutation",
            },
            "performance": {
                "advantage": "比常规分页查询快10-100倍",
                "use_case": "大数据量导出、全店分析",
            },
            "endpoints": {
                "products": "/v1/shopify/bulk/products",
                "orders": "/v1/shopify/bulk/orders",
                "customers": "/v1/shopify/bulk/customers",
                "custom_query": "/v1/shopify/bulk/query",
                "status": "/v1/shopify/bulk/status",
                "cancel": "/v1/shopify/bulk/cancel",
            }
        }
    }
