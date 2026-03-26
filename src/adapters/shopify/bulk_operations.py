"""
Shopify GraphQL Bulk Operations 适配器
用于高效处理大量数据查询

文档: https://shopify.dev/docs/api/usage/bulk-operations/queries
"""
import asyncio
import json
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional

import httpx

from config.settings import settings


class ShopifyBulkOperations:
    """Shopify GraphQL Bulk Operations 客户端"""
    
    API_VERSION = "2025-01"  # 升级到最新版本
    
    def __init__(self):
        self.shop_url = settings.SHOPIFY_SHOP_URL
        self.access_token = settings.SHOPIFY_ACCESS_TOKEN
        self.endpoint = f"https://{self.shop_url}/admin/api/{self.API_VERSION}/graphql.json"
        self.poll_interval = 1.0  # 状态轮询间隔(秒)
        self.max_wait_time = 600  # 最大等待时间(秒)
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "X-Shopify-Access-Token": self.access_token,
            "Content-Type": "application/json",
        }
    
    async def _execute(self, query: str, variables: Optional[Dict] = None) -> Dict[str, Any]:
        """执行GraphQL查询"""
        headers = self._get_headers()
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.endpoint,
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            result = response.json()
            
            if "errors" in result:
                raise Exception(f"GraphQL Error: {result['errors']}")
            
            return result.get("data", {})
    
    async def run_query(
        self, 
        query: str, 
        poll_interval: float = None,
        max_wait_time: int = None,
        on_progress: Optional[Callable[[str, int], None]] = None
    ) -> List[Dict[str, Any]]:
        """
        运行批量查询操作
        
        Args:
            query: GraphQL查询字符串
            poll_interval: 轮询间隔(秒)
            max_wait_time: 最大等待时间(秒)
            on_progress: 进度回调函数 (status, percent)
        
        Returns:
            解析后的数据列表
        """
        poll_interval = poll_interval or self.poll_interval
        max_wait_time = max_wait_time or self.max_wait_time
        
        # 1. 启动批量操作
        operation_id = await self._start_bulk_query(query)
        print(f"[BulkOp] 启动批量操作: {operation_id}")
        
        # 2. 轮询状态
        start_time = datetime.now()
        while True:
            status_info = await self._get_operation_status(operation_id)
            status = status_info.get("status")
            
            # 计算进度
            object_count = status_info.get("objectCount", 0)
            if on_progress:
                percent = min(100, int((datetime.now() - start_time).seconds / 10))
                on_progress(status, percent)
            
            print(f"[BulkOp] 状态: {status}, 对象数: {object_count}")
            
            if status == "COMPLETED":
                # 操作完成，下载结果
                url = status_info.get("url")
                if url:
                    return await self._download_and_parse(url)
                return []
            
            elif status == "FAILED":
                error_code = status_info.get("errorCode")
                raise Exception(f"批量操作失败: {error_code}")
            
            elif status == "CANCELED":
                raise Exception("批量操作被取消")
            
            # 检查超时
            if (datetime.now() - start_time).seconds > max_wait_time:
                await self._cancel_operation(operation_id)
                raise TimeoutError("批量操作超时")
            
            await asyncio.sleep(poll_interval)
    
    async def _start_bulk_query(self, query: str) -> str:
        """启动批量查询"""
        mutation = """
        mutation bulkOperationRunQuery($query: String!) {
          bulkOperationRunQuery(query: $query) {
            bulkOperation {
              id
              status
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        result = await self._execute(mutation, {"query": query})
        operation = result.get("bulkOperationRunQuery", {})
        
        errors = operation.get("userErrors", [])
        if errors:
            raise Exception(f"启动批量操作失败: {errors}")
        
        bulk_op = operation.get("bulkOperation", {})
        return bulk_op.get("id", "").split("/")[-1]
    
    async def _get_operation_status(self, operation_id: str) -> Dict[str, Any]:
        """获取批量操作状态"""
        query = """
        query {
          currentBulkOperation {
            id
            status
            errorCode
            createdAt
            completedAt
            objectCount
            fileSize
            url
            partialDataUrl
          }
        }
        """
        
        result = await self._execute(query)
        operation = result.get("currentBulkOperation", {})
        
        return {
            "id": operation.get("id", "").split("/")[-1],
            "status": operation.get("status"),
            "errorCode": operation.get("errorCode"),
            "createdAt": operation.get("createdAt"),
            "completedAt": operation.get("completedAt"),
            "objectCount": operation.get("objectCount", 0),
            "fileSize": operation.get("fileSize"),
            "url": operation.get("url"),
            "partialDataUrl": operation.get("partialDataUrl"),
        }
    
    async def _cancel_operation(self, operation_id: str) -> bool:
        """取消批量操作"""
        mutation = """
        mutation bulkOperationCancel($id: ID!) {
          bulkOperationCancel(id: $id) {
            bulkOperation {
              id
              status
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        result = await self._execute(mutation, {"id": f"gid://shopify/BulkOperation/{operation_id}"})
        cancel_result = result.get("bulkOperationCancel", {})
        
        errors = cancel_result.get("userErrors", [])
        if errors:
            print(f"[BulkOp] 取消操作警告: {errors}")
            return False
        
        return True
    
    async def _download_and_parse(self, url: str) -> List[Dict[str, Any]]:
        """下载并解析结果文件 (JSONL格式)"""
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            
            # JSONL格式: 每行一个JSON对象
            lines = response.text.strip().split("\n")
            results = []
            
            for line in lines:
                if line.strip():
                    try:
                        data = json.loads(line)
                        results.append(data)
                    except json.JSONDecodeError:
                        continue
            
            print(f"[BulkOp] 下载完成，共 {len(results)} 条记录")
            return results
    
    # ======================================
    # 便捷方法
    # ======================================
    
    async def get_all_products(
        self,
        include_variants: bool = True,
        include_images: bool = False,
        on_progress: Optional[Callable[[str, int], None]] = None
    ) -> List[Dict[str, Any]]:
        """
        获取所有产品 (使用Bulk Operations)
        
        比常规分页查询效率提升10-100倍
        """
        # 构建查询
        variant_fragment = """
        variants {
          edges {
            node {
              id
              sku
              price
              inventoryQuantity
            }
          }
        }
        """ if include_variants else ""
        
        images_fragment = """
        images {
          edges {
            node {
              id
              url
              altText
            }
          }
        }
        """ if include_images else ""
        
        query = f"""
        {{
          products {{
            edges {{
              node {{
                id
                title
                description
                vendor
                productType
                tags
                createdAt
                updatedAt
                {variant_fragment}
                {images_fragment}
              }}
            }}
          }}
        }}
        """
        
        results = await self.run_query(query, on_progress=on_progress)
        
        # 转换为标准格式
        products = []
        for item in results:
            product = item.get("node", item)
            products.append(self._transform_product(product))
        
        return products
    
    async def get_all_orders(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        on_progress: Optional[Callable[[str, int], None]] = None
    ) -> List[Dict[str, Any]]:
        """获取所有订单 (使用Bulk Operations)"""
        date_filter = ""
        if start_date:
            date_filter += f'createdAt: ">={start_date.isoformat()}"'
        if end_date:
            if date_filter:
                date_filter += " "
            date_filter += f'createdAt: "<={end_date.isoformat()}"'
        
        query = f"""
        {{
          orders({date_filter}) {{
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
                lineItems {{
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
        
        results = await self.run_query(query, on_progress=on_progress)
        
        orders = []
        for item in results:
            order = item.get("node", item)
            orders.append(self._transform_order(order))
        
        return orders
    
    async def get_all_customers(
        self,
        on_progress: Optional[Callable[[str, int], None]] = None
    ) -> List[Dict[str, Any]]:
        """获取所有客户"""
        query = """
        {
          customers {
            edges {
              node {
                id
                firstName
                lastName
                email
                phone
                createdAt
                updatedAt
                ordersCount
                totalSpent
              }
            }
          }
        }
        """
        
        results = await self.run_query(query, on_progress=on_progress)
        
        customers = []
        for item in results:
            customer = item.get("node", item)
            customers.append({
                "id": customer.get("id", "").split("/")[-1],
                "first_name": customer.get("firstName"),
                "last_name": customer.get("lastName"),
                "email": customer.get("email"),
                "phone": customer.get("phone"),
                "created_at": customer.get("createdAt"),
                "orders_count": customer.get("ordersCount"),
                "total_spent": customer.get("totalSpent"),
            })
        
        return customers
    
    def _transform_product(self, data: Dict) -> Dict[str, Any]:
        """转换产品数据格式"""
        variants = []
        variant_edges = data.get("variants", {}).get("edges", [])
        for edge in variant_edges:
            node = edge.get("node", {})
            variants.append({
                "id": node.get("id", "").split("/")[-1],
                "sku": node.get("sku"),
                "price": node.get("price"),
                "inventory_quantity": node.get("inventoryQuantity"),
            })
        
        images = []
        image_edges = data.get("images", {}).get("edges", [])
        for edge in image_edges:
            node = edge.get("node", {})
            images.append({
                "id": node.get("id", "").split("/")[-1],
                "url": node.get("url"),
                "alt": node.get("altText"),
            })
        
        return {
            "id": data.get("id", "").split("/")[-1],
            "title": data.get("title"),
            "description": data.get("description"),
            "vendor": data.get("vendor"),
            "product_type": data.get("productType"),
            "tags": data.get("tags", []),
            "created_at": data.get("createdAt"),
            "updated_at": data.get("updatedAt"),
            "variants": variants,
            "images": images,
        }
    
    def _transform_order(self, data: Dict) -> Dict[str, Any]:
        """转换订单数据格式"""
        items = []
        line_items = data.get("lineItems", {}).get("edges", [])
        for edge in line_items:
            node = edge.get("node", {})
            items.append({
                "title": node.get("title"),
                "quantity": node.get("quantity"),
                "unit_price": node.get("originalUnitPriceSet", {}).get("shopMoney", {}).get("amount"),
            })
        
        return {
            "id": data.get("name", "").replace("#", ""),
            "created_at": data.get("createdAt"),
            "financial_status": data.get("displayFinancialStatus"),
            "fulfillment_status": data.get("displayFulfillmentStatus"),
            "total": data.get("totalPriceSet", {}).get("shopMoney", {}).get("amount"),
            "currency": data.get("totalPriceSet", {}).get("shopMoney", {}).get("currencyCode"),
            "customer": {
                "first_name": data.get("customer", {}).get("firstName"),
                "last_name": data.get("customer", {}).get("lastName"),
                "email": data.get("customer", {}).get("email"),
            },
            "line_items": items,
        }
    
    async def cancel_current_operation(self) -> bool:
        """取消当前运行的批量操作"""
        status = await self._get_operation_status("")
        operation_id = status.get("id")
        
        if status.get("status") in ["RUNNING", "CREATED"]:
            return await self._cancel_operation(operation_id)
        
        return False


# 全局实例
shopify_bulk = ShopifyBulkOperations()
