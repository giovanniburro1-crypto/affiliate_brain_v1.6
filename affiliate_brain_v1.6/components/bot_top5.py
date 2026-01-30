import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict

def get_bot_top5(period_days: int = 7, date_from: str = None, date_to: str = None) -> List[Dict]:
    """
    Получает TOP-5 кампаний от Bot Agent
    
    Args:
        period_days: количество дней (если date_from/date_to не указаны)
        date_from: начальная дата в формате YYYY-MM-DD
        date_to: конечная дата в формате YYYY-MM-DD
    """
    try:
        from Logic_Blocks_Bot.agents import BotAgent
        
        BASE_DIR = Path(__file__).parent.parent
        db_path = BASE_DIR / "Affiliate_Data_Core.db"
        logic_blocks_path = BASE_DIR / "Logic_Blocks_Bot"
        
        bot = BotAgent(str(db_path), str(logic_blocks_path))
        results = bot.analyze_period(
            period_days=period_days,
            date_from=date_from,
            date_to=date_to,
            limit=5
        )
        bot.close()
        
        # Форматируем результаты для фронтенда
        formatted = []
        for campaign in results:
            formatted.append({
                "campaign_id": campaign.get("campaign_id"),
                "campaign": campaign.get("campaign"),
                "traffic_source": campaign.get("traffic_source"),
                "token1": campaign.get("token1"),
                "verdict": campaign.get("verdict"),
                "bot_score": round(campaign.get("bot_score", 0), 1),
                "confidence": round(campaign.get("confidence", 0), 1),
                "roi": round(campaign.get("roi", 0), 1),
                "profit": round(campaign.get("profit", 0), 2),
                "spend": round(campaign.get("spend", 0), 2),
                "conversions": campaign.get("conversions", 0),
                "reasoning": campaign.get("reasoning", ""),
                "stability": {
                    "trend": campaign.get("stability", {}).get("trend", "UNKNOWN"),
                    "days_stable": campaign.get("stability", {}).get("days_stable", 0),
                    "volatility_score": round(campaign.get("stability", {}).get("volatility_score", 0), 1)
                }
            })
        
        return formatted
    
    except Exception as e:
        print(f"Error in get_bot_top5: {e}")
        import traceback
        traceback.print_exc()
        return []
