#!/usr/bin/env python3
"""
Amazon SP-API Uploads API 适配器
上传文件到 Amazon，供其他 API 使用

官方文档:
- https://developer-docs.amazon.com/sp-api/docs/uploads-api-use-case-guide
- https://developer-docs.amazon.com/sp-api/reference/uploads-v2020-11-01

关键概念:
- Upload Destination: 上传目的地
- 预签名 URL: 用于直接上传文件到 S3
- MD5 校验: 确保文件完整性
- resource: 使用上传文件的 API 资源路径

使用场景:
- A+ Content 图片上传
- Messaging API 附件上传
- 其他需要文件上传的场景

上传流程:
1. 调用 create_upload_destination() 创建上传目的地
2. 使用返回的 url 直接上传文件到 S3
3. 获取 uploadDestinationId 用于后续 API 调用
"""
import hashlib
import base64
from typing import Any, Dict, Optional

import httpx

from config.settings import settings


class UploadsAPI:
    """
    Uploads API - 文件上传管理
    
    功能:
    - 创建上传目的地
    - 上传文件到 Amazon S3
    - 管理上传凭证
    
    使用流程:
    1. create_upload_destination(resource, content_type, content_md5)
    2. 使用返回的 url 上传文件 (直接 PUT 到 S3)
    3. 使用 uploadDestinationId 在其他 API 中引用
    
    应用场景:
    - A+ Content 图片
    - Messaging 附件
    - 其他文件上传需求
    """
    
    # API 端点
    BASE_URL = "https://sellingpartnerapi-na.amazon.com"
    ENDPOINT = "/uploads/2020-11-01"
    
    def __init__(self, marketplace: str = "ATVPDKIKX0DER"):
        self.marketplace = marketplace
        self.auth = self._get_auth()
    
    def _get_auth(self):
        """获取认证信息"""
        from adapters.amazon.sp_api import AmazonSPAPI
        client = AmazonSPAPI(marketplace=self.marketplace)
        return client.auth
    
    async def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        access_token = await self.auth.get_access_token()
        return {
            "x-amz-access-token": access_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    
    @staticmethod
    def calculate_md5(file_content: bytes) -> str:
        """
        计算文件内容的 MD5 hash
        
        Args:
            file_content: 文件内容 (bytes)
            
        Returns:
            Base64 编码的 MD5 hash
            
        Example:
            with open('image.jpg', 'rb') as f:
                content = f.read()
                md5 = UploadsAPI.calculate_md5(content)
        """
        md5_hash = hashlib.md5(file_content).digest()
        return base64.b64encode(md5_hash).decode('utf-8')
    
    @staticmethod
    def calculate_md5_from_string(content: str) -> str:
        """
        计算字符串内容的 MD5 hash
        
        Args:
            content: 字符串内容
            
        Returns:
            Base64 编码的 MD5 hash
        """
        return UploadsAPI.calculate_md5(content.encode('utf-8'))
    
    async def create_upload_destination(
        self,
        resource: str,
        content_type: str,
        content_md5: str
    ) -> Dict[str, Any]:
        """
        创建上传目的地
        
        返回上传所需的信息，包括:
        - uploadDestinationId: 上传目的地ID (用于后续API引用)
        - url: 预签名 S3 URL (用于直接上传文件)
        - headers: 上传时需要的 HTTP 头
        
        Args:
            resource: 使用上传文件的 API 资源路径
                例如:
                - "/aplus/2020-11-01/contentDocuments" (A+ Content)
                - "/messaging/v1/orders/{orderId}/messages/legalDisclosure" (Messaging)
            content_type: 文件 MIME 类型
                例如: "image/jpeg", "image/png", "application/pdf"
            content_md5: 文件内容的 Base64 MD5 hash
                使用 calculate_md5() 方法计算
                
        Returns:
            {
                "uploadDestinationId": "amzn1.sp...",
                "url": "https://s3.amazonaws.com/...",
                "headers": {
                    "Content-MD5": "...",
                    "Content-Type": "..."
                }
            }
            
        Example:
            # 1. 准备文件
            with open('product-image.jpg', 'rb') as f:
                content = f.read()
            
            # 2. 计算 MD5
            content_md5 = UploadsAPI.calculate_md5(content)
            
            # 3. 创建上传目的地
            result = await api.create_upload_destination(
                resource="/aplus/2020-11-01/contentDocuments",
                content_type="image/jpeg",
                content_md5=content_md5
            )
            
            # 4. 获取上传信息
            upload_id = result["uploadDestinationId"]
            upload_url = result["url"]
        """
        headers = await self._get_headers()
        
        params = {
            "marketplaceIds": self.marketplace,
            "contentMD5": content_md5,
            "contentType": content_type,
            "resource": resource
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}/uploadDestinations",
                headers=headers,
                params=params
            )
            response.raise_for_status()
            return response.json()
    
    async def upload_file(
        self,
        upload_url: str,
        file_content: bytes,
        content_type: str,
        content_md5: str
    ) -> bool:
        """
        上传文件到 S3
        
        使用 create_upload_destination 返回的 url 直接上传文件。
        这是一个直接的 HTTP PUT 请求，不需要 LWA Token。
        
        Args:
            upload_url: 预签名 S3 URL (从 create_upload_destination 获取)
            file_content: 文件内容 (bytes)
            content_type: 文件 MIME 类型
            content_md5: 文件内容的 Base64 MD5 hash
            
        Returns:
            True 如果上传成功
            
        Raises:
            HTTPStatusError: 如果上传失败
            
        Example:
            # 1. 读取文件
            with open('product-image.jpg', 'rb') as f:
                content = f.read()
            
            # 2. 计算 MD5
            content_md5 = UploadsAPI.calculate_md5(content)
            
            # 3. 创建上传目的地
            dest = await api.create_upload_destination(...)
            
            # 4. 上传文件
            success = await api.upload_file(
                upload_url=dest["url"],
                file_content=content,
                content_type="image/jpeg",
                content_md5=content_md5
            )
        """
        headers = {
            "Content-Type": content_type,
            "Content-MD5": content_md5
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                upload_url,
                headers=headers,
                content=file_content
            )
            response.raise_for_status()
            return response.status_code == 200
    
    async def upload_file_complete(
        self,
        resource: str,
        file_path: str,
        content_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        完整文件上传流程 (便捷方法)
        
        封装了创建上传目的地 + 上传文件的完整流程
        
        Args:
            resource: API 资源路径
            file_path: 本地文件路径
            content_type: 文件 MIME 类型 (可选，自动检测)
            
        Returns:
            {
                "success": True/False,
                "uploadDestinationId": "...",
                "message": "..."
            }
            
        Example:
            result = await api.upload_file_complete(
                resource="/aplus/2020-11-01/contentDocuments",
                file_path="/path/to/image.jpg"
            )
            
            if result["success"]:
                print(f"上传成功: {result['uploadDestinationId']}")
        """
        import os
        import mimetypes
        
        # 1. 读取文件
        with open(file_path, 'rb') as f:
            file_content = f.read()
        
        # 2. 检测 content type
        if content_type is None:
            content_type, _ = mimetypes.guess_type(file_path)
            if content_type is None:
                content_type = "application/octet-stream"
        
        # 3. 计算 MD5
        content_md5 = self.calculate_md5(file_content)
        
        # 4. 创建上传目的地
        try:
            dest = await self.create_upload_destination(
                resource=resource,
                content_type=content_type,
                content_md5=content_md5
            )
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to create upload destination: {e}"
            }
        
        # 5. 上传文件
        try:
            success = await self.upload_file(
                upload_url=dest["url"],
                file_content=file_content,
                content_type=content_type,
                content_md5=content_md5
            )
            
            if success:
                return {
                    "success": True,
                    "uploadDestinationId": dest["uploadDestinationId"],
                    "message": "File uploaded successfully"
                }
            else:
                return {
                    "success": False,
                    "message": "Upload failed"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Upload failed: {e}"
            }


# 便捷函数
async def upload_image_for_aplus(
    file_path: str,
    marketplace: str = "ATVPDKIKX0DER"
) -> Dict[str, Any]:
    """
    便捷函数：为 A+ Content 上传图片
    
    Args:
        file_path: 图片文件路径
        marketplace: 市场ID
        
    Returns:
        上传结果，包含 uploadDestinationId
    """
    api = UploadsAPI(marketplace=marketplace)
    return await api.upload_file_complete(
        resource="/aplus/2020-11-01/contentDocuments",
        file_path=file_path
    )


async def upload_attachment_for_messaging(
    order_id: str,
    file_path: str,
    marketplace: str = "ATVPDKIKX0DER"
) -> Dict[str, Any]:
    """
    便捷函数：为 Messaging API 上传附件
    
    Args:
        order_id: 订单ID
        file_path: 文件路径
        marketplace: 市场ID
        
    Returns:
        上传结果
    """
    api = UploadsAPI(marketplace=marketplace)
    return await api.upload_file_complete(
        resource=f"/messaging/v1/orders/{order_id}/messages/legalDisclosure",
        file_path=file_path
    )
