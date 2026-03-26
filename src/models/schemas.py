"""
玄机系统数据模型
兼容Pydantic v1 (Python 3.6)
"""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PlatformType(str, Enum):
    """电商平台类型"""
    AMAZON = "amazon"
    SHOPIFY = "shopify"
    TIKTOK = "tiktok"


class OrderStatus(str, Enum):
    """订单状态"""
    PENDING = "pending"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


# ======================================
# 通用响应模型
# ======================================

class BaseResponse(BaseModel):
    """基础响应模型"""
    class Config:
        orm_mode = True
    
    success: bool = True
    message: str = "success"
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class PaginatedResponse(BaseResponse):
    """分页响应模型"""
    total: int = 0
    page: int = 1
    page_size: int = 50
    has_more: bool = False


# ======================================
# 订单模型
# ======================================

class OrderItem(BaseModel):
    """订单商品项"""
    class Config:
        orm_mode = True
    
    sku: str
    asin: Optional[str] = None
    product_name: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal


class Order(BaseModel):
    """订单模型"""
    class Config:
        orm_mode = True
    
    order_id: str
    platform: PlatformType
    marketplace: Optional[str] = None
    store_id: str
    
    status: OrderStatus
    order_date: datetime
    
    buyer_name: Optional[str] = None
    buyer_email: Optional[str] = None
    
    items: List[OrderItem] = []
    subtotal: Decimal
    shipping: Decimal
    tax: Decimal
    total: Decimal
    currency: str = "USD"
    
    shipping_address: Optional[Dict[str, Any]] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class OrderListResponse(PaginatedResponse):
    """订单列表响应"""
    data: List[Order] = []


# ======================================
# 库存模型
# ======================================

class Inventory(BaseModel):
    """库存模型"""
    class Config:
        orm_mode = True
    
    sku: str
    asin: Optional[str] = None
    platform: PlatformType
    store_id: str
    
    product_name: Optional[str] = None
    
    quantity_available: int = 0
    quantity_inbound: int = 0
    quantity_reserved: int = 0
    
    warehouse_id: Optional[str] = None
    condition: str = "New"  # New, Used, etc.
    
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class InventoryListResponse(PaginatedResponse):
    """库存列表响应"""
    data: List[Inventory] = []


# ======================================
# 广告模型
# ======================================

class AdCampaign(BaseModel):
    """广告活动模型"""
    class Config:
        orm_mode = True
    
    campaign_id: str
    platform: PlatformType
    store_id: str
    
    name: str
    status: str  # ENABLED, PAUSED, etc.
    
    budget: Decimal
    budget_type: str = "DAILY"  # DAILY, LIFETIME
    
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    targeting: Optional[Dict[str, Any]] = None


class AdReport(BaseModel):
    """广告报告模型"""
    class Config:
        orm_mode = True
    
    campaign_id: str
    date: datetime
    
    impressions: int = 0
    clicks: int = 0
    ctr: Decimal = Decimal("0")
    
    spend: Decimal = Decimal("0")
    sales: Decimal = Decimal("0")
    
    acos: Optional[Decimal] = None  # Advertising Cost of Sales
    roas: Optional[Decimal] = None  # Return on Ad Spend


# ======================================
# Catalog Items 模型
# ======================================

class CatalogItem(BaseModel):
    """产品目录项"""
    class Config:
        orm_mode = True
    
    asin: str
    marketplace: str
    
    title: Optional[str] = None
    brand: Optional[str] = None
    manufacturer: Optional[str] = None
    product_type: Optional[str] = None
    
    images: List[Dict[str, Any]] = []
    attributes: Dict[str, Any] = {}
    sales_ranks: List[Dict[str, Any]] = []
    
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class CatalogItemListResponse(PaginatedResponse):
    """产品目录列表响应"""
    data: List[CatalogItem] = []


# ======================================
# A+ Content 模型
# ======================================

class APlusContentModule(BaseModel):
    """A+内容模块"""
    class Config:
        orm_mode = True
    
    module_type: str  # StandardImageTextOverlay, StandardSingleImageHighlights, etc.
    text: Optional[str] = None
    image_url: Optional[str] = None
    image_caption: Optional[str] = None


class APlusContentDocument(BaseModel):
    """A+内容文档"""
    class Config:
        orm_mode = True
    
    content_reference_key: str
    name: str
    content_type: str = "EBC"  # EBC, BrandStory
    locale: str = "en-US"
    status: str = "APPROVED"  # APPROVED, REJECTED, DRAFT
    
    modules: List[APlusContentModule] = []
    asins: List[str] = []
    
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class APlusContentListResponse(PaginatedResponse):
    """A+内容列表响应"""
    data: List[APlusContentDocument] = []


# ======================================
# Reports 模型
# ======================================

class Report(BaseModel):
    """报告任务"""
    class Config:
        orm_mode = True
    
    report_id: str
    report_type: str
    marketplace_ids: List[str] = []
    
    status: str  # IN_QUEUE, IN_PROGRESS, DONE, CANCELLED, FATAL
    processing_status: Optional[str] = None
    
    data_start_time: Optional[datetime] = None
    data_end_time: Optional[datetime] = None
    
    report_document_id: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class ReportListResponse(PaginatedResponse):
    """报告列表响应"""
    data: List[Report] = []


# ======================================
# Pricing 模型
# ======================================

class CompetitivePrice(BaseModel):
    """竞争价格信息"""
    class Config:
        orm_mode = True
    
    asin: str
    marketplace: str
    
    condition: str = "New"
    landed_price: Optional[Decimal] = None
    listing_price: Optional[Decimal] = None
    shipping_price: Optional[Decimal] = None
    
    buy_box_eligible: bool = False
    buy_box_winner: bool = False


class PricingListResponse(PaginatedResponse):
    """定价列表响应"""
    data: List[CompetitivePrice] = []


# ======================================
# Listings 模型
# ======================================

class ListingItem(BaseModel):
    """Listing商品"""
    class Config:
        orm_mode = True
    
    sku: str
    seller_id: str
    marketplace: str
    
    asin: Optional[str] = None
    product_type: Optional[str] = None
    
    status: str = "ACTIVE"  # ACTIVE, INACTIVE
    
    attributes: Dict[str, Any] = {}
    
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ListingListResponse(PaginatedResponse):
    """Listing列表响应"""
    data: List[ListingItem] = []


# ======================================
# Feed 模型
# ======================================

class Feed(BaseModel):
    """Feed任务"""
    class Config:
        orm_mode = True
    
    feed_id: str
    feed_type: str
    marketplace_ids: List[str] = []
    
    status: str  # IN_QUEUE, IN_PROGRESS, DONE, CANCELLED, FATAL
    
    result_feed_document_id: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class FeedListResponse(PaginatedResponse):
    """Feed列表响应"""
    data: List[Feed] = []


# ======================================
# Finances 模型
# ======================================

class FinancialEventGroup(BaseModel):
    """财务事件组"""
    class Config:
        orm_mode = True
    
    financial_event_group_id: str
    processing_status: str  # OPEN, CLOSED
    
    fund_transfer_date: Optional[datetime] = None
    original_total: Dict[str, Any] = {}  # { "currencyCode": "USD", "currencyAmount": 100.00 }
    converted_total: Dict[str, Any] = {}
    
    marketplace_id: Optional[str] = None
    
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class FinancialEvent(BaseModel):
    """财务事件"""
    class Config:
        orm_mode = True
    
    event_type: str  # ProductCharges, ShippingCharges, FBAFees, Commission, Refund, etc.
    amazon_order_id: Optional[str] = None
    seller_order_id: Optional[str] = None
    
    amount: Dict[str, Any] = {}  # { "currencyCode": "USD", "currencyAmount": 10.00 }
    fee_amount: Optional[Dict[str, Any]] = None
    
    posted_date: Optional[datetime] = None
    description: Optional[str] = None


class Transaction(BaseModel):
    """交易记录"""
    class Config:
        orm_mode = True
    
    transaction_id: str
    transaction_type: str  # Order, Refund, Fee, ServiceFee, Transfer, etc.
    transaction_status: str
    
    posted_date: datetime
    
    marketplace_id: Optional[str] = None
    amazon_order_id: Optional[str] = None
    
    transaction_amount: Dict[str, Any] = {}  # { "currencyCode": "USD", "amount": 100.00 }
    
    related_identifiers: List[Dict[str, Any]] = []


class OrderProfitSummary(BaseModel):
    """订单利润摘要 (灵犀集成专用)"""
    class Config:
        orm_mode = True
    
    order_id: str
    
    revenue: Dict[str, float] = {}  # { "product_charges": 100.0, "shipping_charges": 10.0, "total": 110.0 }
    fees: Dict[str, float] = {}     # { "fba_fees": 15.0, "commission": 15.0, "other": 5.0, "total": 35.0 }
    
    profit: float
    profit_margin: float  # 百分比，如 68.18 表示 68.18%
    
    currency: str = "USD"


class DailyFinancialSummary(BaseModel):
    """每日财务摘要 (灵犀集成专用)"""
    class Config:
        orm_mode = True
    
    date: str  # YYYY-MM-DD
    
    orders_count: int
    total_revenue: float
    total_fees: float
    total_profit: float
    
    avg_order_value: float
    refund_amount: float


class FinancialEventGroupListResponse(PaginatedResponse):
    """财务事件组列表响应"""
    data: List[FinancialEventGroup] = []


class FinancialEventListResponse(PaginatedResponse):
    """财务事件列表响应"""
    data: List[FinancialEvent] = []


class TransactionListResponse(PaginatedResponse):
    """交易列表响应"""
    data: List[Transaction] = []


# ======================================
# 同步任务模型
# ======================================

class SyncTask(BaseModel):
    """数据同步任务"""
    class Config:
        orm_mode = True
    
    task_id: str
    platform: PlatformType
    store_id: str
    
    task_type: str  # orders, inventory, ads
    status: str  # pending, running, completed, failed
    
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    items_processed: int = 0
    items_failed: int = 0
    error_message: Optional[str] = None
