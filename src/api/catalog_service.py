#!/usr/bin/env python3
"""
玄机系统 - API目录服务 (API Catalog Service)
版本: v0.4.0
功能: 自动发现所有可用API，供灵犀动态调用

包含平台:
- Amazon SP-API (180+ 端点)
- Shopify GraphQL API (50+ 端点)
- TikTok Shop API (规划中)
"""
import inspect
import pkgutil
import sys
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, asdict
from pathlib import Path

# 添加玄机路径
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')


@dataclass
class APIMetadata:
    """API元数据结构"""
    name: str                    # API名称
    platform: str               # 平台 (amazon/shopify/tiktok)
    module: str                 # 模块名
    class_name: str             # 类名
    method: str                 # 方法名
    description: str            # 描述
    parameters: List[Dict]      # 参数列表
    return_type: str            # 返回类型
    version_added: str          # 添加版本
    endpoint_type: str          # 端点类型 (REST/GraphQL)
    auth_required: bool         # 是否需要认证
    rate_limit: Optional[str]   # 限流信息
    example: Optional[str]      # 使用示例


class APICatalogService:
    """
    API目录服务
    
    自动扫描玄机系统所有可用API，生成元数据目录
    供灵犀系统动态发现和调用
    """
    
    def __init__(self):
        self.apis: List[APIMetadata] = []
        self._discover_all_apis()
    
    def _discover_all_apis(self):
        """发现所有平台的API"""
        self._discover_amazon_apis()
        self._discover_shopify_apis()
        self._discover_tiktok_apis()
    
    def _discover_amazon_apis(self):
        """发现Amazon SP-API"""
        try:
            from adapters import amazon as amazon_pkg
            self._scan_module(amazon_pkg, "amazon")
        except Exception as e:
            print(f"[警告] 扫描Amazon模块失败: {e}")
    
    def _discover_shopify_apis(self):
        """发现Shopify API"""
        try:
            from adapters import shopify as shopify_pkg
            self._scan_module(shopify_pkg, "shopify")
        except Exception as e:
            print(f"[警告] 扫描Shopify模块失败: {e}")
    
    def _discover_tiktok_apis(self):
        """发现TikTok API (规划中)"""
        # TikTok API尚未实现，预留接口
        pass
    
    def _scan_module(self, module, platform: str):
        """扫描模块中的所有API类"""
        module_path = Path(module.__file__).parent
        
        for importer, modname, ispkg in pkgutil.iter_modules([str(module_path)]):
            if ispkg or modname.startswith('_'):
                continue
            
            try:
                full_module_name = f"adapters.{platform}.{modname}"
                module_obj = importer.find_module(modname).load_module(modname)
                
                # 扫描类
                for name, obj in inspect.getmembers(module_obj):
                    if inspect.isclass(obj) and not name.startswith('_'):
                        # 跳过辅助类
                        if any(skip in name.lower() for skip in ['enum', 'config', 'status', 'limiter']):
                            continue
                        
                        self._scan_class(obj, platform, modname, name)
                        
            except Exception as e:
                print(f"[警告] 扫描模块 {modname} 失败: {e}")
    
    def _scan_class(self, cls, platform: str, module: str, class_name: str):
        """扫描类中的公共方法"""
        # 获取类中的所有方法
        for method_name, method in inspect.getmembers(cls, predicate=inspect.isfunction):
            # 跳过私有方法和特殊方法
            if method_name.startswith('_'):
                continue
            
            # 跳过辅助方法
            if any(skip in method_name.lower() for skip in ['helper', 'util', 'private']):
                continue
            
            try:
                # 解析方法签名
                sig = inspect.signature(method)
                params = []
                
                for param_name, param in sig.parameters.items():
                    if param_name in ['self', 'cls']:
                        continue
                    
                    param_info = {
                        "name": param_name,
                        "type": str(param.annotation) if param.annotation != inspect.Parameter.empty else "Any",
                        "required": param.default == inspect.Parameter.empty,
                        "default": str(param.default) if param.default != inspect.Parameter.empty else None
                    }
                    params.append(param_info)
                
                # 确定版本
                version = self._get_version(platform, module, class_name, method_name)
                
                # 确定端点类型
                endpoint_type = self._get_endpoint_type(platform)
                
                # 生成描述
                description = self._generate_description(method, method_name)
                
                # 创建API元数据
                api = APIMetadata(
                    name=f"{platform}.{class_name}.{method_name}",
                    platform=platform,
                    module=module,
                    class_name=class_name,
                    method=method_name,
                    description=description,
                    parameters=params,
                    return_type=str(sig.return_annotation) if sig.return_annotation != inspect.Parameter.empty else "Any",
                    version_added=version,
                    endpoint_type=endpoint_type,
                    auth_required=True,
                    rate_limit=self._get_rate_limit(platform),
                    example=self._generate_example(platform, class_name, method_name, params)
                )
                
                self.apis.append(api)
                
            except Exception as e:
                print(f"[警告] 扫描方法 {method_name} 失败: {e}")
    
    def _get_version(self, platform: str, module: str, class_name: str, method_name: str) -> str:
        """获取API添加版本"""
        # v0.4.0 新增API
        v04_modules = {
            'amazon': ['data_kiosk_api', 'supply_sources_api', 'tokens_api', 'solicitations_api', 'uploads_api'],
            'shopify': ['ab_test_manager', 'homepage_optimizer', 'asset_manager', 'bulk_operations']
        }
        
        if platform in v04_modules and module in v04_modules[platform]:
            return "0.4.0"
        
        # v0.3.x API
        return "0.3.1"
    
    def _get_endpoint_type(self, platform: str) -> str:
        """获取端点类型"""
        endpoint_types = {
            'amazon': 'REST',
            'shopify': 'GraphQL',
            'tiktok': 'REST'
        }
        return endpoint_types.get(platform, 'REST')
    
    def _get_rate_limit(self, platform: str) -> Optional[str]:
        """获取限流信息"""
        rate_limits = {
            'amazon': '动态限流 (读取x-amzn-RateLimit头)',
            'shopify': '50 points/秒 (GraphQL)',
            'tiktok': '待定'
        }
        return rate_limits.get(platform)
    
    def _generate_description(self, method: Callable, method_name: str) -> str:
        """生成方法描述"""
        # 使用docstring
        if method.__doc__:
            # 取第一行
            doc = method.__doc__.strip().split('\n')[0][:100]
            return doc
        
        # 默认描述
        descriptions = {
            'get': f'获取{method_name[4:]}',
            'create': f'创建{method_name[7:]}',
            'update': f'更新{method_name[7:]}',
            'delete': f'删除{method_name[7:]}',
            'list': f'列出{method_name[5:]}',
        }
        
        for prefix, desc in descriptions.items():
            if method_name.startswith(prefix):
                return desc
        
        return f'执行 {method_name}'
    
    def _generate_example(self, platform: str, class_name: str, method_name: str, params: List[Dict]) -> str:
        """生成使用示例"""
        # 构建示例参数
        example_params = []
        for param in params:
            if param['required']:
                if 'str' in param['type']:
                    example_params.append(f"{param['name']}='example'")
                elif 'int' in param['type']:
                    example_params.append(f"{param['name']}=1")
                elif 'list' in param['type'] or 'List' in param['type']:
                    example_params.append(f"{param['name']}=[]")
                else:
                    example_params.append(f"{param['name']}=None")
        
        param_str = ", ".join(example_params)
        
        return f"""
# 调用示例
from adapters.{platform} import {class_name}

client = {class_name}()
result = await client.{method_name}({param_str})
""".strip()
    
    def get_all_apis(self) -> List[Dict]:
        """获取所有API的元数据"""
        return [asdict(api) for api in self.apis]
    
    def get_apis_by_platform(self, platform: str) -> List[Dict]:
        """按平台获取API"""
        return [asdict(api) for api in self.apis if api.platform == platform]
    
    def get_apis_by_version(self, version: str) -> List[Dict]:
        """按版本获取API"""
        return [asdict(api) for api in self.apis if api.version_added == version]
    
    def search_apis(self, keyword: str) -> List[Dict]:
        """搜索API"""
        results = []
        for api in self.apis:
            if (keyword.lower() in api.name.lower() or 
                keyword.lower() in api.description.lower() or
                keyword.lower() in api.method.lower()):
                results.append(asdict(api))
        return results
    
    def get_api_by_name(self, name: str) -> Optional[Dict]:
        """通过名称获取特定API"""
        for api in self.apis:
            if api.name == name or api.method == name:
                return asdict(api)
        return None
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取API统计信息"""
        platforms = {}
        versions = {}
        
        for api in self.apis:
            platforms[api.platform] = platforms.get(api.platform, 0) + 1
            versions[api.version_added] = versions.get(api.version_added, 0) + 1
        
        return {
            "total_apis": len(self.apis),
            "platforms": platforms,
            "versions": versions,
            "platform_breakdown": {
                platform: {
                    "count": count,
                    "percentage": f"{count/len(self.apis)*100:.1f}%"
                }
                for platform, count in platforms.items()
            }
        }


# 便捷函数
def get_api_catalog() -> Dict[str, Any]:
    """获取完整API目录"""
    service = APICatalogService()
    return {
        "version": "0.4.0",
        "catalog_version": "1.0.0",
        "timestamp": __import__('datetime').datetime.now().isoformat(),
        "statistics": service.get_statistics(),
        "apis": service.get_all_apis()
    }


if __name__ == "__main__":
    # 测试运行
    catalog = APICatalogService()
    stats = catalog.get_statistics()
    
    print("=" * 60)
    print("玄机系统 API 目录")
    print("=" * 60)
    print(f"\n总API数: {stats['total_apis']}")
    print(f"\n平台分布:")
    for platform, info in stats['platform_breakdown'].items():
        print(f"  - {platform}: {info['count']} ({info['percentage']})")
    
    print(f"\n版本分布:")
    for version, count in stats['versions'].items():
        print(f"  - v{version}: {count}")
    
    print("\n" + "=" * 60)
    print("\n示例API:")
    for api in catalog.apis[:5]:
        print(f"  - {api.name}")
        print(f"    描述: {api.description[:50]}...")
        print(f"    版本: v{api.version_added}")
        print()
