"""
Анализ profit по компаниям за последние 14 дней
С расчётом daily ROI для каждого дня отдельно
Матчит additional_monetization по token1 prefixes
"""

import sqlite3
import re
from pathlib import Path
from datetime import datetime, timedelta

DB_PATH = Path(__file__).parent.parent / "Affiliate_Data_Core.db"

def extract_token_prefix(token1):
    if not token1:
        return None
    match = re.match(r'^(\d+)', token1)
    return match.group(1) if match else None

def get_analysis_by_sources(traffic_source: str = None):
    """
    Получить анализ profit по компаниям за последние 14 дней
    Возвращает: список компаний с daily profit и ROI для каждого дня
    """
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        
        # Сегодня минус 13 дней назад (14 дней включительно)
        today = datetime.now().date()
        date_to = today.isoformat()
        date_from = (today - timedelta(days=13)).isoformat()
        
        # ШАГ 1: Получить все компании и их данные по дням за период
        query = """
            SELECT 
                campaign,
                date,
                cost,
                revenue,
                clicks
            FROM traffic_stats
            WHERE date >= ? AND date <= ?
        """
        
        params = [date_from, date_to]
        
        if traffic_source:
            query += " AND traffic_source = ?"
            params.append(traffic_source)
        
        query += " ORDER BY date DESC, cost DESC"
        
        cursor.execute(query, params)
        all_rows = cursor.fetchall()
        
        if not all_rows:
            return []
        
        # ШАГ 2: Группируем по campaign и собираем данные по дням
        campaigns_data = {}
        
        for campaign, date, cost, revenue, clicks in all_rows:
            if campaign not in campaigns_data:
                campaigns_data[campaign] = {
                    'dates': set(),
                    'daily': {}
                }
            
            campaigns_data[campaign]['dates'].add(date)
            
            if date not in campaigns_data[campaign]['daily']:
                campaigns_data[campaign]['daily'][date] = {
                    'cost': 0,
                    'revenue': 0,
                    'clicks': 0
                }
            
            campaigns_data[campaign]['daily'][date]['cost'] += cost
            campaigns_data[campaign]['daily'][date]['revenue'] += revenue
            campaigns_data[campaign]['daily'][date]['clicks'] += clicks
        
        # ШАГ 3: Добавляем matched additional_monetization profit
        # Получаем token1 prefixes для каждой компании
        for campaign in campaigns_data.keys():
            cursor.execute("""
                SELECT DISTINCT token1 FROM traffic_stats
                WHERE campaign = ? AND date >= ? AND date <= ?
            """, [campaign, date_from, date_to])
            
            tokens = [row[0] for row in cursor.fetchall() if row[0]]
            prefixes = set(extract_token_prefix(t) for t in tokens)
            prefixes.discard(None)
            
            # Сохраняем первый token1 для отображения
            first_token1 = tokens[0] if tokens else ''
            campaigns_data[campaign]['token1'] = first_token1
            
            # Получить additional profit по дням
            if prefixes:
                placeholders = ','.join('?' * len(prefixes))
                add_query = f"""
                    SELECT 
                        date,
                        SUM(profit)
                    FROM additional_monetization
                    WHERE CAST(SUBSTR(token1, 1, INSTR(token1 || '_', '_')-1) AS TEXT) IN ({placeholders})
                    AND date >= ? AND date <= ?
                    GROUP BY date
                """
                
                cursor.execute(add_query, list(prefixes) + [date_from, date_to])
                
                for date, profit in cursor.fetchall():
                    if date in campaigns_data[campaign]['daily']:
                        campaigns_data[campaign]['daily'][date]['additional_profit'] = profit or 0
                    else:
                        campaigns_data[campaign]['daily'][date] = {
                            'cost': 0,
                            'revenue': 0,
                            'clicks': 0,
                            'additional_profit': profit or 0
                        }
        
        # ШАГ 4: Построить результат с максимум 15 компаний (по cost DESC)
        result = []
        
        # Сортируем компании по total cost за период
        campaigns_sorted = sorted(
            campaigns_data.items(),
            key=lambda x: sum(d.get('cost', 0) for d in x[1]['daily'].values()),
            reverse=True
        )[:15]
        
        for campaign, data in campaigns_sorted:
            # Генерируем 14 дней от сегодня (назад)
            today = datetime.now().date()
            dates_sorted = []
            for day_offset in range(14):
                date_str = (today - timedelta(days=day_offset)).isoformat()
                dates_sorted.append(date_str)
            
            
            daily_profit = {}
            total_cost = 0
            total_revenue = 0
            
            for date in dates_sorted:
                if date in data['daily']:
                    day_data = data['daily'][date]
                    cost = day_data.get('cost', 0)
                    revenue = day_data.get('revenue', 0)
                    additional_profit = day_data.get('additional_profit', 0)
                else:
                    cost = 0
                    revenue = 0
                    additional_profit = 0
                
                final_revenue = revenue + additional_profit
                profit = final_revenue - cost
                roi = (profit / cost * 100) if cost != 0 else 0
                
                daily_profit[date] = {
                    'profit': round(profit, 2),
                    'cost': round(cost, 2),
                    'roi': round(roi, 2)
                }
                
                total_cost += cost
                total_revenue += final_revenue
            
            total_profit = total_revenue - total_cost
            total_roi = (total_profit / total_cost * 100) if total_cost != 0 else 0
            
            result.append({
                'campaign': campaign,
                'token1': data.get('token1', ''),
                'total_cost': round(total_cost, 2),
                'total_revenue': round(total_revenue, 2),
                'total_profit': round(total_profit, 2),
                'total_roi': round(total_roi, 2),
                'dates': sorted(dates_sorted, reverse=True),
                'daily_profit': daily_profit
            })
        
        conn.close()
        return result
        
    except Exception as e:
        print(f"Error in get_analysis_by_sources: {str(e)}")
        import traceback
        traceback.print_exc()
        return []


def get_traffic_sources():
    """Получить все уникальные traffic_source за последние 14 дней"""
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        
        # Сегодня минус 13 дней назад (14 дней включительно)
        today = datetime.now().date()
        date_to = today.isoformat()
        date_from = (today - timedelta(days=13)).isoformat()
        
        cursor.execute("""
            SELECT DISTINCT traffic_source
            FROM traffic_stats
            WHERE date >= ? AND date <= ?
            ORDER BY traffic_source
        """, [date_from, date_to])
        
        sources = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return sources
        
    except Exception as e:
        print(f"Error in get_traffic_sources: {str(e)}")
        return []

