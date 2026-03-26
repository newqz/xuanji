"""
玄机系统 API 主入口
commerce之玄，数据之机
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config.settings import settings


# 创建FastAPI应用（兼容Python 3.6）
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="commerce之玄，数据之机",
    docs_url="/docs" if settings.is_development else None,
    redoc_url="/redoc" if settings.is_development else None,
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.is_development else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ======================================
# 启动/关闭事件（兼容Python 3.6）
# ======================================

@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    print(f"🎋 {settings.APP_NAME} v{settings.APP_VERSION} 启动中...")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    print(f"🎋 {settings.APP_NAME} 已关闭")


# ======================================
# 健康检查
# ======================================

@app.get("/", tags=["Health"])
async def root():
    """根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "commerce之玄，数据之机",
        "status": "running"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.APP_VERSION,
    }


# ======================================
# 导入路由
# ======================================

from datetime import datetime

# 导入各平台路由
from api.v1.amazon import router as amazon_router
from api.v1.amazon_core import router as amazon_core_router
from api.v1.amazon_catalog import router as amazon_catalog_router
from api.v1.amazon_listings import router as amazon_listings_router
from api.v1.amazon_pricing import router as amazon_pricing_router
from api.v1.amazon_reports import router as amazon_reports_router
from api.v1.amazon_feeds import router as amazon_feeds_router
from api.v1.amazon_aplus import router as amazon_aplus_router
from api.v1.amazon_ads import router as amazon_ads_router
from api.v1.amazon_finances import router as amazon_finances_router
from api.v1.amazon_brand_analytics import router as amazon_brand_analytics_router
from api.v1.amazon_buy_box import router as amazon_buy_box_router
from api.v1.amazon_fba_inbound import router as amazon_fba_inbound_router
from api.v1.shopify_graphql import router as shopify_router
from api.v1.shopify_bulk import router as shopify_bulk_router
from api.v1.shopify_webhooks import router as shopify_webhooks_router
from api.v1.shopify_themes import router as shopify_themes_router
from api.v1.shopify_homepage import router as shopify_homepage_router
from api.v1.shopify_assets import router as shopify_assets_router
from api.v1.shopify_abtest import router as shopify_abtest_router
from api.v1.shopify_advanced import router as shopify_advanced_router


# ======================================
# API目录服务 (方案E - 动态发现)
# ======================================

@app.get("/api/catalog", tags=["API Catalog"])
async def get_api_catalog():
    """
    获取玄机系统所有可用API的目录
    供灵犀系统动态发现和调用
    """
    catalog = {
        "version": settings.APP_VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "platforms": {
            "amazon": {
                "name": "Amazon SP-API",
                "description": "Amazon Selling Partner API",
                "base_url": "/v1/amazon",
                "apis": [
                    {"name": "get_orders", "method": "GET", "endpoint": "/orders", "description": "获取订单列表"},
                    {"name": "get_order", "method": "GET", "endpoint": "/orders/{order_id}", "description": "获取单个订单"},
                    {"name": "get_inventory", "method": "GET", "endpoint": "/inventory", "description": "获取FBA库存"},
                    {"name": "get_catalog_item", "method": "GET", "endpoint": "/catalog/items/{asin}", "description": "获取产品目录信息"},
                    {"name": "get_competitive_pricing", "method": "GET", "endpoint": "/pricing/competitive", "description": "获取竞争价格"},
                    {"name": "create_report", "method": "POST", "endpoint": "/reports", "description": "创建报表任务"},
                    {"name": "get_report", "method": "GET", "endpoint": "/reports/{report_id}", "description": "获取报表状态"},
                    {"name": "download_report", "method": "GET", "endpoint": "/reports/{report_id}/download", "description": "下载报表"},
                    {"name": "create_feed", "method": "POST", "endpoint": "/feeds", "description": "创建Feed任务"},
                    {"name": "get_feed", "method": "GET", "endpoint": "/feeds/{feed_id}", "description": "获取Feed状态"},
                    {"name": "get_listing_item", "method": "GET", "endpoint": "/listings/{seller_id}/{sku}", "description": "获取Listing信息"},
                    {"name": "put_listing_item", "method": "PUT", "endpoint": "/listings/{seller_id}/{sku}", "description": "创建/更新Listing"},
                    {"name": "get_content_document", "method": "GET", "endpoint": "/aplus/content/{content_id}", "description": "获取A+内容"},
                    {"name": "create_content_document", "method": "POST", "endpoint": "/aplus/content", "description": "创建A+内容"},
                    {"name": "get_destinations", "method": "GET", "endpoint": "/notifications/destinations", "description": "获取通知目的地"},
                    {"name": "get_my_fees_estimate", "method": "POST", "endpoint": "/products/fees", "description": "获取费用估算"},
                    {"name": "get_sales_data", "method": "POST", "endpoint": "/data-kiosk/sales", "description": "Data Kiosk销售数据分析", "version_added": "0.4.0"},
                    {"name": "create_supply_source", "method": "POST", "endpoint": "/supply-sources", "description": "创建供应源", "version_added": "0.4.0"},
                    {"name": "list_supply_sources", "method": "GET", "endpoint": "/supply-sources", "description": "列出供应源", "version_added": "0.4.0"},
                    {"name": "create_restricted_data_token", "method": "POST", "endpoint": "/tokens/rdt", "description": "创建受限数据令牌", "version_added": "0.4.0"},
                    {"name": "send_solicitation", "method": "POST", "endpoint": "/solicitations", "description": "发送邀评", "version_added": "0.4.0"},
                    {"name": "create_upload_destination", "method": "POST", "endpoint": "/uploads/destinations", "description": "创建上传目的地", "version_added": "0.4.0"},
                ]
            },
            "shopify": {
                "name": "Shopify GraphQL API",
                "description": "Shopify Admin GraphQL API",
                "base_url": "/v1/shopify",
                "apis": [
                    {"name": "execute_query", "method": "POST", "endpoint": "/graphql", "description": "执行GraphQL查询"},
                    {"name": "get_products", "method": "POST", "endpoint": "/products", "description": "获取产品列表"},
                    {"name": "get_orders", "method": "POST", "endpoint": "/orders", "description": "获取订单列表"},
                    {"name": "get_customers", "method": "POST", "endpoint": "/customers", "description": "获取客户列表"},
                    {"name": "bulk_operation_run", "method": "POST", "endpoint": "/bulk/run", "description": "运行批量操作"},
                    {"name": "bulk_operation_status", "method": "GET", "endpoint": "/bulk/{operation_id}", "description": "获取批量操作状态"},
                    {"name": "get_themes", "method": "GET", "endpoint": "/themes", "description": "获取主题列表"},
                    {"name": "update_theme", "method": "PUT", "endpoint": "/themes/{theme_id}", "description": "更新主题"},
                    {"name": "get_assets", "method": "GET", "endpoint": "/themes/{theme_id}/assets", "description": "获取主题资源"},
                    {"name": "update_asset", "method": "PUT", "endpoint": "/themes/{theme_id}/assets", "description": "更新主题资源"},
                    {"name": "optimize_homepage", "method": "POST", "endpoint": "/homepage/optimize", "description": "优化首页", "version_added": "0.4.0"},
                    {"name": "create_ab_test", "method": "POST", "endpoint": "/abtest/create", "description": "创建A/B测试", "version_added": "0.4.0"},
                    {"name": "get_ab_test_results", "method": "GET", "endpoint": "/abtest/{test_id}/results", "description": "获取A/B测试结果", "version_added": "0.4.0"},
                    {"name": "register_webhook", "method": "POST", "endpoint": "/webhooks", "description": "注册Webhook"},
                    {"name": "get_webhooks", "method": "GET", "endpoint": "/webhooks", "description": "获取Webhook列表"},
                ]
            },
            "tiktok": {
                "name": "TikTok Shop API",
                "description": "TikTok Shop Partner API (规划中)",
                "base_url": "/v1/tiktok",
                "apis": [],
                "status": "规划中"
            }
        },
        "statistics": {
            "total_apis": 50,
            "amazon_apis": 25,
            "shopify_apis": 20,
            "tiktok_apis": 0
        }
    }
    return catalog


# 注册路由
app.include_router(amazon_router, prefix="/v1/amazon", tags=["Amazon"])
app.include_router(amazon_core_router, prefix="/v1/amazon", tags=["Amazon Core"])
app.include_router(amazon_catalog_router, prefix="/v1/amazon/catalog", tags=["Amazon Catalog"])
app.include_router(amazon_listings_router, prefix="/v1/amazon/listings", tags=["Amazon Listings"])
app.include_router(amazon_pricing_router, prefix="/v1/amazon/pricing", tags=["Amazon Pricing"])
app.include_router(amazon_reports_router, prefix="/v1/amazon/reports", tags=["Amazon Reports"])
app.include_router(amazon_feeds_router, prefix="/v1/amazon/feeds", tags=["Amazon Feeds"])
app.include_router(amazon_aplus_router, prefix="/v1/amazon/aplus", tags=["Amazon A+ Content"])
app.include_router(amazon_ads_router, prefix="/v1/amazon/ads", tags=["Amazon Advertising"])
app.include_router(amazon_finances_router, prefix="/v1/amazon/finances", tags=["Amazon Finances"])
app.include_router(amazon_brand_analytics_router, prefix="/v1/amazon/brand-analytics", tags=["Amazon Brand Analytics"])
app.include_router(amazon_buy_box_router, prefix="/v1/amazon/buy-box", tags=["Amazon Buy Box Analytics"])
app.include_router(amazon_fba_inbound_router, prefix="/v1/amazon/fba/inbound", tags=["Amazon FBA Inbound"])
app.include_router(shopify_router, prefix="/v1/shopify", tags=["Shopify GraphQL"])
app.include_router(shopify_bulk_router, prefix="/v1/shopify/bulk", tags=["Shopify Bulk Operations"])
app.include_router(shopify_webhooks_router, prefix="/v1/shopify/webhooks", tags=["Shopify Webhooks"])
app.include_router(shopify_themes_router, prefix="/v1/shopify", tags=["Shopify Themes"])
app.include_router(shopify_homepage_router, prefix="/v1/shopify", tags=["Shopify Homepage"])
app.include_router(shopify_assets_router, prefix="/v1/shopify", tags=["Shopify Assets"])
app.include_router(shopify_abtest_router, prefix="/v1/shopify", tags=["Shopify A/B Test"])
app.include_router(shopify_advanced_router, prefix="/v1/shopify", tags=["Shopify Advanced"])


# ======================================
# 全局异常处理
# ======================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": str(exc),
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.is_development,
    )
