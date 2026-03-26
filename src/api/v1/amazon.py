"""
Amazon SP-API 路由聚合
整合所有Amazon相关路由模块
"""
from fastapi import APIRouter

from api.v1 import amazon_core, amazon_catalog, amazon_aplus, amazon_reports
from api.v1 import amazon_pricing, amazon_listings, amazon_feeds

router = APIRouter()

# 核心接口 (Orders, Inventory)
router.include_router(
    amazon_core.router,
    prefix="",
    tags=["Amazon Core"]
)

# Catalog Items API
router.include_router(
    amazon_catalog.router,
    prefix="/catalog",
    tags=["Amazon Catalog"]
)

# A+ Content API
router.include_router(
    amazon_aplus.router,
    prefix="/aplus",
    tags=["Amazon A+ Content"]
)

# Reports API
router.include_router(
    amazon_reports.router,
    prefix="/reports",
    tags=["Amazon Reports"]
)

# Pricing API
router.include_router(
    amazon_pricing.router,
    prefix="/pricing",
    tags=["Amazon Pricing"]
)

# Listings API
router.include_router(
    amazon_listings.router,
    prefix="/listings",
    tags=["Amazon Listings"]
)

# Feeds API
router.include_router(
    amazon_feeds.router,
    prefix="/feeds",
    tags=["Amazon Feeds"]
)
