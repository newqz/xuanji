"""
Shopify A/B 测试管理器
管理主页变体和测试

支持:
- 创建测试变体
- 流量分配
- 数据收集
- 结果分析
"""
import json
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from adapters.shopify.theme_manager import theme_manager
from adapters.shopify.homepage_optimizer import homepage_optimizer


class HomepageABTestManager:
    """
    主页A/B测试管理器
    
    创建和管理主页变体测试:
    - 创建测试变体
    - 分配流量
    - 收集数据
    - 分析结果
    
    注意: 由于Shopify不直接支持A/B测试API，
    我们使用以下方式实现:
    1. 创建多个主题变体
    2. 通过前端JS或第三方工具分配流量
    3. 收集转化数据
    """
    
    def __init__(self):
        self.tests: Dict[str, Dict] = {}  # 内存存储，实际应使用数据库
    
    async def create_test(
        self,
        name: str,
        description: str,
        variations: List[Dict[str, Any]],
        traffic_split: Optional[List[int]] = None
    ) -> Dict[str, Any]:
        """
        创建A/B测试
        
        Args:
            name: 测试名称
            description: 测试描述
            variations: 变体列表，每个包含:
                - name: 变体名称 (如 "版本A", "版本B")
                - config: 主页配置
            traffic_split: 流量分配比例 (如 [50, 50])
        
        Returns:
            测试信息
        """
        # 获取当前主题
        main_theme = await theme_manager.get_main_theme()
        if not main_theme:
            raise Exception("没有找到当前主题")
        
        theme_id = main_theme["id"]
        
        # 生成测试ID
        test_id = str(uuid.uuid4())[:8]
        
        # 默认平均分配流量
        if not traffic_split:
            traffic_split = [100 // len(variations)] * len(variations)
            # 处理余数
            remainder = 100 - sum(traffic_split)
            if remainder > 0:
                traffic_split[0] += remainder
        
        # 创建变体主题
        variation_themes = []
        for i, variation in enumerate(variations):
            variation_name = f"{main_theme['name']}-AB测试-{name}-{variation['name']}"
            
            # 复制主题并应用变体配置
            # 注意：这里我们保存配置但不实际复制主题
            # 实际使用时需要在Shopify后台手动创建
            variation_themes.append({
                "id": f"variant_{i}",
                "name": variation_name,
                "config": variation.get("config", {}),
                "traffic_percentage": traffic_split[i] if i < len(traffic_split) else 0
            })
        
        # 创建测试记录
        test = {
            "id": test_id,
            "name": name,
            "description": description,
            "status": "draft",  # draft, running, paused, completed
            "created_at": datetime.utcnow().isoformat(),
            "base_theme_id": theme_id,
            "variations": variation_themes,
            "traffic_split": traffic_split,
            "metrics": {
                "views": {v["id"]: 0 for v in variation_themes},
                "conversions": {v["id"]: 0 for v in variation_themes},
            },
            "results": {}
        }
        
        self.tests[test_id] = test
        
        return {
            "success": True,
            "message": "A/B测试已创建",
            "data": {
                "test_id": test_id,
                "name": name,
                "variation_count": len(variations),
                "setup_instructions": [
                    "1. 在Shopify后台复制当前主题",
                    f"2. 创建 {len(variations)} 个主题变体",
                    "3. 应用测试配置到各变体",
                    "4. 使用第三方A/B测试工具(如Google Optimize)分配流量",
                    "5. 开始测试"
                ]
            }
        }
    
    async def generate_variations_from_goal(
        self,
        goal: str = "conversion",
        count: int = 2
    ) -> List[Dict[str, Any]]:
        """
        基于优化目标自动生成测试变体
        """
        # 获取当前主题
        main_theme = await theme_manager.get_main_theme()
        if not main_theme:
            raise Exception("没有找到当前主题")
        
        # 生成优化方案
        try:
            optimization = await homepage_optimizer.generate_optimized_homepage(
                theme_id=main_theme["id"],
                optimization_goal=goal
            )
            
            if optimization.get("success"):
                optimized_template = optimization.get("data", {}).get("optimized_template", {})
            else:
                optimized_template = self._create_default_template()
        except Exception as e:
            print(f"[ABTest] 生成优化方案失败: {e}，使用默认模板")
            optimized_template = self._create_default_template()
        
        variations = []
        
        # 变体A: 当前版本
        variations.append({
            "name": "版本A (当前)",
            "config": {},
            "description": "当前主页配置"
        })
        
        # 变体B: AI优化版本
        if count >= 2:
            variations.append({
                "name": "版本B (AI优化)",
                "config": optimized_template,
                "description": f"针对{goal}优化的版本"
            })
        
        # 变体C: 实验性
        if count >= 3:
            variations.append({
                "name": "版本C (实验性)",
                "config": self._create_experimental_variant(optimized_template),
                "description": "实验性设计"
            })
        
        return variations
    
    def _create_default_template(self) -> Dict:
        """创建默认模板"""
        return {
            "sections": {
                "hero": {
                    "type": "image-banner",
                    "settings": {
                        "banner_heading": "欢迎来到我们的店铺",
                        "banner_text": "发现精选好物",
                        "button_label": "立即选购"
                    }
                },
                "featured_collection": {
                    "type": "featured-collection",
                    "settings": {
                        "title": "热销推荐",
                        "products_to_show": 4
                    }
                }
            },
            "order": ["hero", "featured_collection"]
        }
    
    def _create_experimental_variant(self, base_template: Dict) -> Dict:
        """创建实验性变体"""
        variant = json.loads(json.dumps(base_template))
        sections = variant.get("sections", {})
        
        for section_id, section in sections.items():
            if section.get("type") == "image-banner":
                settings = section.get("settings", {})
                if "image_height" in settings:
                    settings["image_height"] = "medium"
        
        return variant
    
    async def start_test(self, test_id: str) -> Dict[str, Any]:
        """开始A/B测试"""
        test = self.tests.get(test_id)
        if not test:
            raise Exception("测试不存在")
        
        test["status"] = "running"
        test["started_at"] = datetime.utcnow().isoformat()
        
        return {
            "success": True,
            "message": "A/B测试已开始",
            "data": {
                "test_id": test_id,
                "status": "running",
                "variations": [
                    {
                        "id": v["id"],
                        "name": v["name"],
                        "traffic": v["traffic_percentage"]
                    }
                    for v in test["variations"]
                ],
                "note": "请使用第三方工具(如Google Optimize)实现流量分配"
            }
        }
    
    async def record_event(
        self,
        test_id: str,
        variation_id: str,
        event_type: str
    ) -> bool:
        """记录测试事件"""
        test = self.tests.get(test_id)
        if not test:
            return False
        
        if event_type == "view":
            test["metrics"]["views"][variation_id] = test["metrics"]["views"].get(variation_id, 0) + 1
        elif event_type == "conversion":
            test["metrics"]["conversions"][variation_id] = test["metrics"]["conversions"].get(variation_id, 0) + 1
        
        return True
    
    async def get_test_results(self, test_id: str) -> Dict[str, Any]:
        """获取测试结果"""
        test = self.tests.get(test_id)
        if not test:
            raise Exception("测试不存在")
        
        views = test["metrics"]["views"]
        conversions = test["metrics"]["conversions"]
        
        results = []
        winner = None
        max_rate = 0
        
        for variation in test["variations"]:
            vid = variation["id"]
            v_views = views.get(vid, 0)
            v_conversions = conversions.get(vid, 0)
            
            conversion_rate = (v_conversions / v_views * 100) if v_views > 0 else 0
            
            result = {
                "variation_id": vid,
                "name": variation["name"],
                "views": v_views,
                "conversions": v_conversions,
                "conversion_rate": round(conversion_rate, 2)
            }
            
            results.append(result)
            
            if conversion_rate > max_rate:
                max_rate = conversion_rate
                winner = variation
        
        return {
            "success": True,
            "test_id": test_id,
            "status": test["status"],
            "results": results,
            "winner": {
                "id": winner["id"],
                "name": winner["name"],
                "conversion_rate": max_rate
            } if winner else None,
            "recommendation": f"建议采用 {winner['name']}" if winner else "数据不足"
        }
    
    async def apply_winner(self, test_id: str) -> Dict[str, Any]:
        """应用获胜变体"""
        test = self.tests.get(test_id)
        if not test:
            raise Exception("测试不存在")
        
        results = await self.get_test_results(test_id)
        winner = results.get("winner")
        
        if not winner:
            return {
                "success": False,
                "message": "还没有明确的获胜者"
            }
        
        test["status"] = "completed"
        test["completed_at"] = datetime.utcnow().isoformat()
        
        return {
            "success": True,
            "message": f"已应用获胜变体: {winner['name']}",
            "data": {
                "winner": winner,
                "instructions": [
                    f"1. 在Shopify后台找到主题: {winner['name']}",
                    "2. 设置为当前主题",
                    "3. 删除其他测试变体"
                ]
            }
        }
    
    async def list_tests(self) -> List[Dict[str, Any]]:
        """列出所有测试"""
        return [
            {
                "id": test["id"],
                "name": test["name"],
                "status": test["status"],
                "created_at": test["created_at"],
                "variation_count": len(test["variations"])
            }
            for test in self.tests.values()
        ]


# 全局实例
ab_test_manager = HomepageABTestManager()
