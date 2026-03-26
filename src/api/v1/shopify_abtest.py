"""
Shopify A/B 测试 API
管理主页变体和测试
"""
from typing import List, Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from adapters.shopify.ab_test_manager import ab_test_manager

router = APIRouter()


# ======================================
# 数据模型
# ======================================

class CreateTestRequest(BaseModel):
    """创建测试请求"""
    name: str = Field(..., description="测试名称")
    description: str = Field("", description="测试描述")
    goal: str = Field("conversion", description="优化目标: conversion/branding/engagement")
    variation_count: int = Field(2, ge=2, le=3, description="变体数量 (2-3)")
    traffic_split: Optional[List[int]] = Field(None, description="流量分配比例，如 [50, 50]")


class RecordEventRequest(BaseModel):
    """记录事件请求"""
    variation_id: str = Field(..., description="变体ID")
    event_type: str = Field(..., description="事件类型: view/conversion/click")


# ======================================
# 测试管理
# ======================================

@router.get("/ab-tests")
async def list_tests():
    """
    列出所有A/B测试
    
    **返回**:
    - 测试列表
    - 状态、创建时间、变体数量
    """
    try:
        tests = await ab_test_manager.list_tests()
        
        return {
            "success": True,
            "message": f"找到 {len(tests)} 个测试",
            "data": {
                "tests": tests,
                "count": len(tests)
            }
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取测试列表失败: {str(e)}"
        )


@router.post("/ab-tests")
async def create_test(request: CreateTestRequest):
    """
    创建A/B测试
    
    **请求示例**:
    ```json
    {
        "name": "主页Hero优化",
        "description": "测试不同Hero文案的效果",
        "goal": "conversion",
        "variation_count": 2,
        "traffic_split": [50, 50]
    }
    ```
    
    **工作流程**:
    1. 创建测试配置
    2. 自动生成变体
    3. 返回设置指南
    """
    try:
        # 生成变体
        variations = await ab_test_manager.generate_variations_from_goal(
            goal=request.goal,
            count=request.variation_count
        )
        
        # 创建测试
        result = await ab_test_manager.create_test(
            name=request.name,
            description=request.description,
            variations=variations,
            traffic_split=request.traffic_split
        )
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建测试失败: {str(e)}"
        )


@router.get("/ab-tests/{test_id}")
async def get_test(test_id: str):
    """
    获取测试详情
    
    **返回**:
    - 测试配置
    - 变体列表
    - 当前统计数据
    """
    try:
        # 获取测试结果
        results = await ab_test_manager.get_test_results(test_id)
        
        return results
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取测试失败: {str(e)}"
        )


@router.post("/ab-tests/{test_id}/start")
async def start_test(test_id: str):
    """
    开始A/B测试
    
    **说明**:
    - 测试状态变为 "running"
    - 需要配合第三方工具实现流量分配
    - 推荐使用 Google Optimize 或 Optimizely
    """
    try:
        result = await ab_test_manager.start_test(test_id)
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"启动测试失败: {str(e)}"
        )


@router.post("/ab-tests/{test_id}/events")
async def record_event(test_id: str, request: RecordEventRequest):
    """
    记录测试事件
    
    **用途**: 前端调用记录用户行为
    
    **事件类型**:
    - `view`: 页面浏览
    - `click`: 点击
    - `conversion`: 转化 (购买/订阅等)
    
    **示例**:
    ```javascript
    // 页面浏览
    fetch('/v1/shopify/ab-tests/TEST123/events', {
        method: 'POST',
        body: JSON.stringify({
            variation_id: 'variant_0',
            event_type: 'view'
        })
    });
    ```
    """
    try:
        success = await ab_test_manager.record_event(
            test_id=test_id,
            variation_id=request.variation_id,
            event_type=request.event_type
        )
        
        if success:
            return {
                "success": True,
                "message": "事件已记录"
            }
        else:
            return {
                "success": False,
                "message": "测试不存在"
            }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录事件失败: {str(e)}"
        )


@router.get("/ab-tests/{test_id}/results")
async def get_test_results(test_id: str):
    """
    获取测试结果
    
    **返回**:
    - 各变体浏览量
    - 转化率
    - 获胜者
    - 建议
    """
    try:
        results = await ab_test_manager.get_test_results(test_id)
        
        return results
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取结果失败: {str(e)}"
        )


@router.post("/ab-tests/{test_id}/apply-winner")
async def apply_winner(test_id: str):
    """
    应用获胜变体
    
    **说明**:
    - 结束测试
    - 标记获胜变体
    - 提供应用指南
    
    ⚠️ **注意**: 需要手动在Shopify后台应用主题
    """
    try:
        result = await ab_test_manager.apply_winner(test_id)
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"应用获胜者失败: {str(e)}"
        )


# ======================================
# 快捷操作
# ======================================

@router.post("/ab-tests/quick-create")
async def quick_create_test(name: str = "主页优化测试"):
    """
    快速创建A/B测试
    
    **快捷方式**: 一键创建标准测试
    
    **默认配置**:
    - 2个变体 (当前 vs AI优化)
    - 转化率优化目标
    - 50/50 流量分配
    """
    try:
        request = CreateTestRequest(
            name=name,
            description="快速A/B测试",
            goal="conversion",
            variation_count=2,
            traffic_split=[50, 50]
        )
        
        return await create_test(request)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"快速创建失败: {str(e)}"
        )


# ======================================
# 最佳实践指南
# ======================================

@router.get("/ab-tests/guide/best-practices")
async def get_best_practices():
    """
    获取A/B测试最佳实践
    
    **返回**: 测试指南和注意事项
    """
    return {
        "success": True,
        "message": "A/B测试最佳实践",
        "data": {
            "test_duration": {
                "minimum": "7天",
                "recommended": "14天",
                "reason": "需要足够样本量确保统计显著性"
            },
            "traffic_requirements": {
                "minimum_daily": "100访客/变体",
                "recommended": "1000访客/变体",
                "reason": "样本量不足会导致结果不可靠"
            },
            "what_to_test": [
                {
                    "element": "Hero文案",
                    "impact": "高",
                    "reason": "首屏影响第一印象"
                },
                {
                    "element": "CTA按钮",
                    "impact": "高",
                    "reason": "直接影响转化"
                },
                {
                    "element": "产品展示",
                    "impact": "中",
                    "reason": "影响购买决策"
                },
                {
                    "element": "社交证明",
                    "impact": "中",
                    "reason": "影响信任度"
                }
            ],
            "common_mistakes": [
                "测试时间太短",
                "同时测试多个变量",
                "样本量不足",
                "过早结束测试",
                "忽视统计显著性"
            ],
            "tools": [
                {
                    "name": "Google Optimize",
                    "type": "免费",
                    "integration": "需要前端代码"
                },
                {
                    "name": "Optimizely",
                    "type": "付费",
                    "features": "功能全面"
                },
                {
                    "name": "VWO",
                    "type": "付费",
                    "features": "易用性好"
                }
            ]
        }
    }
