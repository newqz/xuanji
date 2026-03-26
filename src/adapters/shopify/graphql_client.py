"""
Shopify GraphQL Admin API 适配器
https://shopify.dev/docs/api/admin-graphql

注意: Shopify REST API已于2024年10月标记为Legacy
2025年2月1日起关键REST端点将停止工作
2025年4月1日起新应用必须使用GraphQL
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx

from config.settings import settings
from models.schemas import Inventory, Order, OrderItem, OrderStatus, PlatformType

# 导入限流和重试处理器
try:
    from .throttling import RetryHandler, RetryConfig
except ImportError:
    from adapters.shopify.throttling import RetryHandler, RetryConfig


class ShopifyGraphQLClient:
    """Shopify GraphQL Admin API 客户端 (带重试机制)"""
    
    API_VERSION = "2025-01"  # 升级到最新版本
    
    def __init__(self):
        self.shop_url = settings.SHOPIFY_SHOP_URL
        self.access_token = settings.SHOPIFY_ACCESS_TOKEN
        self.endpoint = f"https://{self.shop_url}/admin/api/{self.API_VERSION}/graphql.json"
        
        # 初始化重试处理器
        self.retry_handler = RetryHandler(RetryConfig(
            max_retries=3,
            base_delay=1.0,
            max_delay=30.0,
        ))
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "X-Shopify-Access-Token": self.access_token,
            "Content-Type": "application/json",
        }
    
    async def _execute(self, query: str, variables: Optional[Dict] = None) -> Dict[str, Any]:
        """
        执行GraphQL查询 (带重试机制)
        
        自动处理:
        - 429 限流错误
        - 500/502/503/504 服务器错误
        - 指数退避重试
        """
        async def _do_execute():
            headers = self._get_headers()
            
            payload = {"query": query}
            if variables:
                payload["variables"] = variables
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.endpoint,
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
        
        # 使用重试处理器执行
        result = await self.retry_handler.execute_with_retry(_do_execute)
        
        # 检查GraphQL错误
        if "errors" in result:
            raise Exception(f"GraphQL Error: {result['errors']}")
        
        return result.get("data", {})
    
    # ======================================
    # 店铺信息
    # ======================================
    
    async def get_shop_info(self) -> Dict[str, Any]:
        """获取店铺信息"""
        query = """
        {
          shop {
            id
            name
            email
            myshopifyDomain
            primaryDomain {
              url
            }
            currencyCode
            ianaTimezone
            plan {
              displayName
            }
            createdAt
          }
        }
        """
        
        result = await self._execute(query)
        shop = result.get("shop", {})
        
        return {
            "id": shop.get("id", "").split("/")[-1],
            "name": shop.get("name"),
            "email": shop.get("email"),
            "myshopify_domain": shop.get("myshopifyDomain"),
            "domain": shop.get("primaryDomain", {}).get("url", "").replace("https://", ""),
            "currency": shop.get("currencyCode"),
            "timezone": shop.get("ianaTimezone"),
            "plan_name": shop.get("plan", {}).get("displayName"),
            "created_at": shop.get("createdAt"),
        }
    
    # ======================================
    # 订单管理
    # ======================================
    
    async def get_orders(self, first: int = 10) -> List[Order]:
        """获取订单列表"""
        query = f"""
        {{
          orders(first: {first}, sortKey: CREATED_AT, reverse: true) {{
            edges {{
              node {{
                id
                name
                createdAt
                displayFinancialStatus
                displayFulfillmentStatus
                totalPriceSet {{
                  shopMoney {{
                    amount
                    currencyCode
                  }}
                }}
                customer {{
                  firstName
                  lastName
                  email
                }}
                lineItems(first: 5) {{
                  edges {{
                    node {{
                      title
                      quantity
                      originalUnitPriceSet {{
                        shopMoney {{
                          amount
                        }}
                      }}
                    }}
                  }}
                }}
              }}
            }}
          }}
        }}
        """
        
        result = await self._execute(query)
        orders_data = result.get("orders", {}).get("edges", [])
        
        orders = []
        for edge in orders_data:
            node = edge.get("node", {})
            orders.append(self._transform_order(node))
        
        return orders
    
    def _transform_order(self, data: Dict[str, Any]) -> Order:
        """转换GraphQL订单数据为标准模型"""
        # 状态映射
        status_map = {
            "PAID": OrderStatus.PENDING,
            "FULFILLED": OrderStatus.SHIPPED,
            "COMPLETED": OrderStatus.DELIVERED,
            "REFUNDED": OrderStatus.REFUNDED,
        }
        
        # 转换商品项
        items = []
        line_items = data.get("lineItems", {}).get("edges", [])
        for item_edge in line_items:
            item_node = item_edge.get("node", {})
            items.append(OrderItem(
                sku="",  # GraphQL不直接返回SKU
                asin=None,
                product_name=item_node.get("title", ""),
                quantity=int(item_node.get("quantity", 1)),
                unit_price=float(item_node.get("originalUnitPriceSet", {}).get("shopMoney", {}).get("amount", 0)),
                total_price=float(item_node.get("originalUnitPriceSet", {}).get("shopMoney", {}).get("amount", 0)) * int(item_node.get("quantity", 1)),
            ))
        
        total_price = data.get("totalPriceSet", {}).get("shopMoney", {}).get("amount", "0")
        
        return Order(
            order_id=data.get("name", "").replace("#", ""),
            platform=PlatformType.SHOPIFY,
            store_id=self.shop_url.replace(".myshopify.com", ""),
            status=status_map.get(data.get("displayFinancialStatus"), OrderStatus.PENDING),
            order_date=datetime.fromisoformat(data.get("createdAt", "").replace("Z", "+00:00")),
            buyer_name=f"{data.get('customer', {}).get('firstName', '')} {data.get('customer', {}).get('lastName', '')}".strip(),
            buyer_email=data.get("customer", {}).get("email"),
            items=items,
            subtotal=float(total_price),
            shipping=0.0,  # GraphQL需要额外查询
            tax=0.0,
            total=float(total_price),
            currency=data.get("totalPriceSet", {}).get("shopMoney", {}).get("currencyCode", "USD"),
        )
    
    # ======================================
    # 产品管理
    # ======================================
    
    async def get_products(self, first: int = 10) -> List[Dict[str, Any]]:
        """获取产品列表"""
        query = f"""
        {{
          products(first: {first}, sortKey: CREATED_AT, reverse: true) {{
            edges {{
              node {{
                id
                title
                description
                vendor
                productType
                tags
                createdAt
                variants(first: 1) {{
                  edges {{
                    node {{
                      id
                      price
                      sku
                      inventoryQuantity
                    }}
                  }}
                }}
              }}
            }}
          }}
        }}
        """
        
        result = await self._execute(query)
        products_data = result.get("products", {}).get("edges", [])
        
        products = []
        for edge in products_data:
            node = edge.get("node", {})
            variant = node.get("variants", {}).get("edges", [{}])[0].get("node", {})
            
            products.append({
                "id": node.get("id", "").split("/")[-1],
                "title": node.get("title"),
                "body_html": node.get("description"),
                "vendor": node.get("vendor"),
                "product_type": node.get("productType"),
                "tags": node.get("tags", []),
                "created_at": node.get("createdAt"),
                "variant_id": variant.get("id", "").split("/")[-1] if variant else None,
                "price": variant.get("price"),
                "sku": variant.get("sku"),
                "inventory_quantity": variant.get("inventoryQuantity"),
            })
        
        return products
    
    async def create_product(self, title: str, description: str = "", vendor: str = "", 
                           product_type: str = "", tags: List[str] = None) -> Dict[str, Any]:
        """创建新产品"""
        mutation = """
        mutation productCreate($input: ProductInput!) {
          productCreate(input: $input) {
            product {
              id
              title
              description
              vendor
              productType
              tags
              createdAt
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "input": {
                "title": title,
                "descriptionHtml": description,
                "vendor": vendor,
                "productType": product_type,
                "tags": tags or [],
            }
        }
        
        result = await self._execute(mutation, variables)
        product_create = result.get("productCreate", {})
        
        # 检查错误
        errors = product_create.get("userErrors", [])
        if errors:
            raise Exception(f"创建产品失败: {errors}")
        
        return product_create.get("product", {})
    
    async def update_product(self, product_id: str, title: str = None, description: str = None,
                           vendor: str = None, product_type: str = None, tags: List[str] = None) -> Dict[str, Any]:
        """更新产品"""
        mutation = """
        mutation productUpdate($input: ProductInput!) {
          productUpdate(input: $input) {
            product {
              id
              title
              description
              vendor
              productType
              tags
              updatedAt
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        # 构建输入，只包含非None字段
        input_data = {"id": f"gid://shopify/Product/{product_id}"}
        if title:
            input_data["title"] = title
        if description:
            input_data["descriptionHtml"] = description
        if vendor:
            input_data["vendor"] = vendor
        if product_type:
            input_data["productType"] = product_type
        if tags is not None:
            input_data["tags"] = tags
        
        variables = {"input": input_data}
        
        result = await self._execute(mutation, variables)
        product_update = result.get("productUpdate", {})
        
        errors = product_update.get("userErrors", [])
        if errors:
            raise Exception(f"更新产品失败: {errors}")
        
        return product_update.get("product", {})
    
    async def delete_product(self, product_id: str) -> bool:
        """删除产品"""
        mutation = """
        mutation productDelete($input: ProductDeleteInput!) {
          productDelete(input: $input) {
            deletedProductId
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "input": {
                "id": f"gid://shopify/Product/{product_id}"
            }
        }
        
        result = await self._execute(mutation, variables)
        product_delete = result.get("productDelete", {})
        
        errors = product_delete.get("userErrors", [])
        if errors:
            raise Exception(f"删除产品失败: {errors}")
        
        return product_delete.get("deletedProductId") is not None
    
    # ======================================
    # 内容管理 (Pages, Articles) - 新增功能
    # ======================================
    
    async def get_pages(self, first: int = 10) -> List[Dict[str, Any]]:
        """获取自定义页面列表"""
        query = f"""
        {{
          pages(first: {first}, sortKey: UPDATED_AT, reverse: true) {{
            edges {{
              node {{
                id
                title
                body
                handle
                templateSuffix
                createdAt
                updatedAt
              }}
            }}
          }}
        }}
        """
        
        result = await self._execute(query)
        pages_data = result.get("pages", {}).get("edges", [])
        
        pages = []
        for edge in pages_data:
            node = edge.get("node", {})
            pages.append({
                "id": node.get("id", "").split("/")[-1],
                "title": node.get("title"),
                "body_html": node.get("body"),
                "handle": node.get("handle"),
                "template_suffix": node.get("templateSuffix"),
                "created_at": node.get("createdAt"),
                "updated_at": node.get("updatedAt"),
            })
        
        return pages
    
    async def create_page(self, title: str, body: str, handle: str = None, 
                         template_suffix: str = None) -> Dict[str, Any]:
        """
        创建自定义页面
        
        用途: 灵犀AI生成品牌故事、营销页面等
        """
        mutation = """
        mutation pageCreate($page: PageCreateInput!) {
          pageCreate(page: $page) {
            page {
              id
              title
              body
              handle
              templateSuffix
              createdAt
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        input_data = {
            "title": title,
            "body": body,
        }
        if handle:
            input_data["handle"] = handle
        if template_suffix:
            input_data["templateSuffix"] = template_suffix
        
        variables = {"page": input_data}
        
        result = await self._execute(mutation, variables)
        page_create = result.get("pageCreate", {})
        
        errors = page_create.get("userErrors", [])
        if errors:
            raise Exception(f"创建页面失败: {errors}")
        
        return page_create.get("page", {})
    
    async def update_page(self, page_id: str, title: str = None, body: str = None,
                         handle: str = None) -> Dict[str, Any]:
        """更新自定义页面"""
        mutation = """
        mutation pageUpdate($input: PageUpdateInput!) {
          pageUpdate(input: $input) {
            page {
              id
              title
              body
              handle
              updatedAt
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        input_data = {"id": f"gid://shopify/Page/{page_id}"}
        if title:
            input_data["title"] = title
        if body:
            input_data["body"] = body
        if handle:
            input_data["handle"] = handle
        
        variables = {"input": input_data}
        
        result = await self._execute(mutation, variables)
        page_update = result.get("pageUpdate", {})
        
        errors = page_update.get("userErrors", [])
        if errors:
            raise Exception(f"更新页面失败: {errors}")
        
        return page_update.get("page", {})
    
    async def get_blogs(self, first: int = 10) -> List[Dict[str, Any]]:
        """获取博客列表"""
        query = f"""
        {{
          blogs(first: {first}) {{
            edges {{
              node {{
                id
                title
                handle
              }}
            }}
          }}
        }}
        """
        
        result = await self._execute(query)
        blogs_data = result.get("blogs", {}).get("edges", [])
        
        blogs = []
        for edge in blogs_data:
            node = edge.get("node", {})
            blogs.append({
                "id": node.get("id", "").split("/")[-1],
                "title": node.get("title"),
                "handle": node.get("handle"),
            })
        
        return blogs
    
    async def create_article(self, blog_id: str, title: str, content: str, 
                            author: str = "AI Assistant") -> Dict[str, Any]:
        """
        创建博客文章
        
        用途: 灵犀AI生成SEO博客内容
        """
        mutation = """
        mutation articleCreate($input: ArticleCreateInput!) {
          articleCreate(input: $input) {
            article {
              id
              title
              content
              handle
              createdAt
              blog {
                title
              }
              author {
                name
              }
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "input": {
                "blogId": f"gid://shopify/Blog/{blog_id}",
                "title": title,
                "content": content,
                "author": {
                    "name": author
                }
            }
        }
        
        result = await self._execute(mutation, variables)
        article_create = result.get("articleCreate", {})
        
        errors = article_create.get("userErrors", [])
        if errors:
            raise Exception(f"创建文章失败: {errors}")
        
        return article_create.get("article", {})
    
    # ======================================
    # 库存管理
    # ======================================
    
    async def update_inventory(self, inventory_item_id: str, location_id: str, 
                              available: int) -> Dict[str, Any]:
        """更新库存数量"""
        mutation = """
        mutation inventorySetOnHandQuantities($input: InventorySetOnHandQuantitiesInput!) {
          inventorySetOnHandQuantities(input: $input) {
            inventoryAdjustmentGroup {
              id
              changes {
                name
                delta
              }
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "input": {
                "quantities": [
                    {
                        "inventoryItemId": f"gid://shopify/InventoryItem/{inventory_item_id}",
                        "locationId": f"gid://shopify/Location/{location_id}",
                        "quantity": available,
                    }
                ]
            }
        }
        
        result = await self._execute(mutation, variables)
        inventory_set = result.get("inventorySetOnHandQuantities", {})
        
        errors = inventory_set.get("userErrors", [])
        if errors:
            raise Exception(f"更新库存失败: {errors}")
        
        return inventory_set.get("inventoryAdjustmentGroup", {})


# 全局GraphQL客户端实例
shopify_gql_client = ShopifyGraphQLClient()
