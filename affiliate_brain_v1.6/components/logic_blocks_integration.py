"""
Integration of Logic Blocks with AI Council Analysis
Интеграция всех 7 блоков знаний для рекомендаций
"""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

try:
    from Logic_Blocks.block_1_base import AffiliateKnowledgeBase
    from Logic_Blocks.block_2_optimize import AffiliateOptimizationEngine
    from Logic_Blocks.block_3_crisis import AffiliateBlacklistEngine
    from Logic_Blocks.block_4_volatility import AffiliateVolatilityPhase4
    from Logic_Blocks.block_5_scale import AffiliateExperimentsPhase5
    from Logic_Blocks.block_6_payouts import AffiliatePayoutEnginePhase6
    from Logic_Blocks.block_7_analytics import AffiliateAnalyticsEngine
except ImportError as e:
    print(f"⚠️ Warning: Could not import Logic Blocks: {e}")


def get_logic_blocks_recommendations(db_path: str, campaign_id: str, period_days: int = 7):
    """
    Получает рекомендации от всех 7 Logic Blocks для кампании
    
    Args:
        db_path: путь к БД
        campaign_id: ID кампании
        period_days: период анализа (дней)
    
    Returns:
        dict с рекомендациями от каждого блока
    """
    
    try:
        # Получаем данные кампании
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Метрики за период
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=period_days - 1)
        
        cursor.execute("""
            SELECT 
                SUM(cost) as cost,
                SUM(revenue) as revenue,
                SUM(clicks) as clicks,
                AVG(CAST(revenue / NULLIF(cost, 0) as REAL)) as avg_roi
            FROM traffic_stats
            WHERE campaign_id = ? AND date BETWEEN ? AND ?
        """, (campaign_id, start_date, end_date))
        
        metrics = cursor.fetchone()
        conn.close()
        
        if not metrics or not metrics[0]:
            return {
                "status": "error",
                "message": f"No data found for campaign {campaign_id}"
            }
        
        cost = metrics[0] or 0
        revenue = metrics[1] or 0
        clicks = metrics[2] or 0
        roi = ((revenue - cost) / cost * 100) if cost > 0 else 0
        profit = revenue - cost
        
        # Структура рекомендаций
        recommendations = {
            "campaign_id": campaign_id,
            "period_days": period_days,
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "cost": round(cost, 2),
                "revenue": round(revenue, 2),
                "profit": round(profit, 2),
                "roi": round(roi, 2),
                "clicks": clicks
            },
            "blocks_analysis": [],
            "summary": {
                "total_blocks": 7,
                "successful": 0,
                "failed": 0,
                "key_actions": []
            }
        }
        
        # ============ Block 1: Base Knowledge ============
        try:
            kb = AffiliateKnowledgeBase()
            base_analysis = kb.analyze_campaign({
                "cost": cost,
                "revenue": revenue,
                "clicks": clicks,
                "roi": roi
            })
            recommendations["blocks_analysis"].append({
                "block": 1,
                "name": "Base Knowledge",
                "status": "✅",
                "insights": base_analysis if isinstance(base_analysis, str) else str(base_analysis)[:500]
            })
            recommendations["summary"]["successful"] += 1
        except Exception as e:
            recommendations["blocks_analysis"].append({
                "block": 1,
                "name": "Base Knowledge",
                "status": "❌",
                "error": str(e)
            })
            recommendations["summary"]["failed"] += 1
        
        # ============ Block 2: Optimization Engine ============
        try:
            opt_engine = AffiliateOptimizationEngine()
            optimization = opt_engine.optimize({
                "cost": cost,
                "revenue": revenue,
                "roi": roi,
                "profit": profit
            })
            opt_text = optimization if isinstance(optimization, str) else str(optimization)
            recommendations["blocks_analysis"].append({
                "block": 2,
                "name": "Optimization Engine",
                "status": "✅",
                "insights": opt_text[:500]
            })
            
            # Добавляем ключевые действия
            if "increase" in opt_text.lower():
                recommendations["summary"]["key_actions"].append("💰 Увеличить бюджет")
            if "reduce" in opt_text.lower() or "decrease" in opt_text.lower():
                recommendations["summary"]["key_actions"].append("⬇️ Снизить расходы")
            
            recommendations["summary"]["successful"] += 1
        except Exception as e:
            recommendations["blocks_analysis"].append({
                "block": 2,
                "name": "Optimization Engine",
                "status": "❌",
                "error": str(e)
            })
            recommendations["summary"]["failed"] += 1
        
        # ============ Block 3: Crisis Detection ============
        try:
            blacklist_engine = AffiliateBlacklistEngine()
            crisis = blacklist_engine.check_crisis({
                "roi": roi,
                "profit": profit,
                "cost": cost
            })
            crisis_text = crisis if isinstance(crisis, str) else str(crisis)
            recommendations["blocks_analysis"].append({
                "block": 3,
                "name": "Crisis Detection",
                "status": "✅",
                "insights": crisis_text[:500]
            })
            
            if "crisis" in crisis_text.lower() or "stop" in crisis_text.lower():
                recommendations["summary"]["key_actions"].append("🚨 ВНИМАНИЕ: Возможный кризис!")
            
            recommendations["summary"]["successful"] += 1
        except Exception as e:
            recommendations["blocks_analysis"].append({
                "block": 3,
                "name": "Crisis Detection",
                "status": "❌",
                "error": str(e)
            })
            recommendations["summary"]["failed"] += 1
        
        # ============ Block 4: Volatility Analysis ============
        try:
            volatility_engine = AffiliateVolatilityPhase4()
            volatility = volatility_engine.analyze({
                "roi": roi,
                "profit": profit,
                "cost": cost
            })
            vol_text = volatility if isinstance(volatility, str) else str(volatility)
            recommendations["blocks_analysis"].append({
                "block": 4,
                "name": "Volatility Analysis",
                "status": "✅",
                "insights": vol_text[:500]
            })
            
            if "high" in vol_text.lower() or "volatile" in vol_text.lower():
                recommendations["summary"]["key_actions"].append("📊 Высокая волатильность - требуется мониторинг")
            
            recommendations["summary"]["successful"] += 1
        except Exception as e:
            recommendations["blocks_analysis"].append({
                "block": 4,
                "name": "Volatility Analysis",
                "status": "❌",
                "error": str(e)
            })
            recommendations["summary"]["failed"] += 1
        
        # ============ Block 5: Scaling Strategy ============
        try:
            scale_engine = AffiliateExperimentsPhase5()
            scaling = scale_engine.evaluate_scale({
                "cost": cost,
                "revenue": revenue,
                "roi": roi,
                "profit": profit
            })
            scale_text = scaling if isinstance(scaling, str) else str(scaling)
            recommendations["blocks_analysis"].append({
                "block": 5,
                "name": "Scaling Strategy",
                "status": "✅",
                "insights": scale_text[:500]
            })
            
            if "scale" in scale_text.lower():
                recommendations["summary"]["key_actions"].append("📈 Потенциал для масштабирования")
            
            recommendations["summary"]["successful"] += 1
        except Exception as e:
            recommendations["blocks_analysis"].append({
                "block": 5,
                "name": "Scaling Strategy",
                "status": "❌",
                "error": str(e)
            })
            recommendations["summary"]["failed"] += 1
        
        # ============ Block 6: Payout Optimization ============
        try:
            payout_engine = AffiliatePayoutEnginePhase6()
            payout = payout_engine.calculate({
                "revenue": revenue,
                "roi": roi,
                "profit": profit
            })
            payout_text = payout if isinstance(payout, str) else str(payout)
            recommendations["blocks_analysis"].append({
                "block": 6,
                "name": "Payout Optimization",
                "status": "✅",
                "insights": payout_text[:500]
            })
            
            recommendations["summary"]["successful"] += 1
        except Exception as e:
            recommendations["blocks_analysis"].append({
                "block": 6,
                "name": "Payout Optimization",
                "status": "❌",
                "error": str(e)
            })
            recommendations["summary"]["failed"] += 1
        
        # ============ Block 7: Analytics & Reporting ============
        try:
            analytics_engine = AffiliateAnalyticsEngine()
            analytics = analytics_engine.generate_report({
                "cost": cost,
                "revenue": revenue,
                "roi": roi,
                "profit": profit,
                "clicks": clicks
            })
            analytics_text = analytics if isinstance(analytics, str) else str(analytics)
            recommendations["blocks_analysis"].append({
                "block": 7,
                "name": "Analytics & Reporting",
                "status": "✅",
                "insights": analytics_text[:500]
            })
            
            recommendations["summary"]["successful"] += 1
        except Exception as e:
            recommendations["blocks_analysis"].append({
                "block": 7,
                "name": "Analytics & Reporting",
                "status": "❌",
                "error": str(e)
            })
            recommendations["summary"]["failed"] += 1
        
        return {
            "status": "success",
            "data": recommendations
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "status": "error",
            "message": f"Error in logic_blocks_recommendations: {str(e)}"
        }


def integrate_with_ai_council(logic_blocks_recs: dict, ai_council_recs: dict) -> dict:
    """
    Интегрирует рекомендации от Logic Blocks с рекомендациями от AI Council
    
    Args:
        logic_blocks_recs: рекомендации от Logic Blocks
        ai_council_recs: рекомендации от AI Council
    
    Returns:
        Объединенные рекомендации
    """
    
    if logic_blocks_recs.get("status") != "success":
        return ai_council_recs  # Возвращаем только AI Council, если Logic Blocks не удались
    
    integrated = {
        "campaign_id": logic_blocks_recs["data"]["campaign_id"],
        "timestamp": datetime.now().isoformat(),
        "metrics": logic_blocks_recs["data"]["metrics"],
        "analysis": {
            "ai_council": ai_council_recs if isinstance(ai_council_recs, dict) else {},
            "logic_blocks": logic_blocks_recs["data"],
        },
        "combined_recommendation": {
            "priority": "HIGH" if logic_blocks_recs["data"]["summary"]["failed"] == 0 else "MEDIUM",
            "key_actions": list(set(logic_blocks_recs["data"]["summary"]["key_actions"])),
            "confidence": f"{logic_blocks_recs['data']['summary']['successful']}/7 blocks successful",
            "next_steps": [
                "✅ Review Logic Blocks recommendations",
                "✅ Compare with AI Council analysis",
                "✅ Make data-driven decision"
            ]
        }
    }
    
    return integrated
