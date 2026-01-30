"""
Модуль для расчёта Statistics by Templates
Берёт данные из traffic_stats и additional_monetization
Группирует по traffic_source (шаблонам)
Матчит по первым цифрам token1
"""

import sqlite3
import re
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "Affiliate_Data_Core.db"

def extract_token_prefix(token1):
    """Извлечь первые цифры из token1"""
    if not token1:
        return None
    match = re.match(r'^(\d+)', token1)
    return match.group(1) if match else None

def get_templates_stats(date_from: str = None, date_to: str = None):
    """Статистика по источникам трафика с дополнительной монетизацией"""
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        
        # ШАГ 1: Получить данные из traffic_stats по traffic_source
        query_traffic = """
            SELECT 
                traffic_source,
                token1,
                SUM(cost) as total_cost,
                SUM(revenue) as total_revenue,
                SUM(clicks) as total_clicks
            FROM traffic_stats
            WHERE traffic_source IS NOT NULL
        """
        
        conditions = []
        if date_from:
            conditions.append(f"date >= '{date_from}'")
        if date_to:
            conditions.append(f"date <= '{date_to}'")
        
        if conditions:
            query_traffic += " AND " + " AND ".join(conditions)
        
        query_traffic += " GROUP BY traffic_source, token1"
        
        cursor.execute(query_traffic)
        traffic_results = cursor.fetchall()
        
        # Создаём словарь traffic_source -> {cost, revenue, clicks, token_prefixes}
        traffic_data = {}
        token_to_source = {}  # Маппинг token_prefix -> traffic_source
        
        for source, token1, cost, revenue, clicks in traffic_results:
            if source not in traffic_data:
                traffic_data[source] = {
                    'cost': 0,
                    'revenue': 0,
                    'clicks': 0,
                    'tokens': set()
                }
            
            traffic_data[source]['cost'] += cost or 0
            traffic_data[source]['revenue'] += revenue or 0
            traffic_data[source]['clicks'] += clicks or 0
            
            # Извлекаем первые цифры из token1
            token_prefix = extract_token_prefix(token1)
            if token_prefix:
                traffic_data[source]['tokens'].add(token_prefix)
                token_to_source[token_prefix] = source
        
        # ШАГ 2: Получить дополнительный доход из additional_monetization
        query_additional = """
            SELECT 
                token1,
                SUM(revenue) as total_revenue
            FROM additional_monetization
            WHERE token1 IS NOT NULL AND token1 != ''
        """
        
        if conditions:
            query_additional += " AND " + " AND ".join(conditions)
        
        query_additional += " GROUP BY token1"
        
        cursor.execute(query_additional)
        additional_results = cursor.fetchall()
        
        # Создаём словарь source -> total_additional_profit
        source_additional_profit = {}
        
        for token1, revenue in additional_results:
            token_prefix = extract_token_prefix(token1)
            if token_prefix and token_prefix in token_to_source:
                source = token_to_source[token_prefix]
                if source not in source_additional_profit:
                    source_additional_profit[source] = 0
                source_additional_profit[source] += revenue or 0
        
        # ШАГ 3: Объединить данные и рассчитать метрики
        result = []
        total_spend = 0
        total_revenue = 0
        total_pl = 0
        
        for source in sorted(traffic_data.keys()):
            traffic = traffic_data[source]
            cost = traffic['cost']
            revenue = traffic['revenue']
            additional_revenue = source_additional_profit.get(source, 0)  # дополнительная revenue
            
            # Revenue = traffic revenue + дополнительная revenue
            final_revenue = revenue + additional_revenue
            
            # P/L = Revenue - Cost
            pl = final_revenue - cost
            
            # ROI = (P/L / Cost) * 100, если Cost != 0
            roi = (pl / cost * 100) if cost != 0 else 0
            
            result.append({
                'template': source,
                'spend': round(cost, 2),
                'revenue': round(final_revenue, 2),
                'pl': round(pl, 2),
                'roi': round(roi, 2)
            })
            
            # Накапливаем для TOTAL
            total_spend += cost
            total_revenue += final_revenue
            total_pl += pl
        
        # TOTAL строка
        total_roi = (total_pl / total_spend * 100) if total_spend != 0 else 0
        
        result.append({
            'template': 'TOTAL',
            'spend': round(total_spend, 2),
            'revenue': round(total_revenue, 2),
            'pl': round(total_pl, 2),
            'roi': round(total_roi, 2)
        })
        
        conn.close()
        return result
        
    except Exception as e:
        print(f"Error in get_templates_stats: {str(e)}")
        import traceback
        traceback.print_exc()
        return []
