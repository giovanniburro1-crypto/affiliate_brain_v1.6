import sqlite3
import pandas as pd
from datetime import datetime


class AffiliateDatabase:
    
    def __init__(self, db_path):
        self.db_path = db_path
    
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def get_metrics(self, date_from, date_to):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Основные метрики из traffic_stats
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(cost), 0) as total_spend,
                    COALESCE(SUM(revenue), 0) as total_revenue,
                    COALESCE(SUM(clicks), 0) as clicks,
                    COALESCE(SUM(conversions), 0) as conversions
                FROM traffic_stats
                WHERE date BETWEEN ? AND ?
            """, (date_from, date_to))
            
            base_row = cursor.fetchone()
            base_spend = base_row[0] or 0
            base_revenue = base_row[1] or 0
            clicks = int(base_row[2] or 0)
            conversions = int(base_row[3] or 0)
            
            # Доп монетизация
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(revenue), 0) as add_revenue,
                    COALESCE(SUM(cost), 0) as add_cost
                FROM additional_monetization
                WHERE date BETWEEN ? AND ?
            """, (date_from, date_to))
            
            add_row = cursor.fetchone()
            add_revenue = add_row[0] or 0
            add_cost = add_row[1] or 0
            
            # Итого
            total_spend = base_spend + add_cost
            total_revenue = base_revenue + add_revenue
            total_profit = total_revenue - total_spend
            
            roi = (total_profit / total_spend * 100) if total_spend > 0 else 0
            
            return {
                'total_spend': total_spend,
                'total_revenue': total_revenue,
                'profit': total_profit,
                'clicks': clicks,
                'conversions': conversions,
                'roi': roi,
                'base_revenue': base_revenue,
                'add_revenue': add_revenue
            }
        except Exception as e:
            print(f"Error in get_metrics: {str(e)}")
            return {
                'total_spend': 0,
                'total_revenue': 0,
                'profit': 0,
                'clicks': 0,
                'conversions': 0,
                'roi': 0,
                'base_revenue': 0,
                'add_revenue': 0
            }
        finally:
            conn.close()
    
    def get_all_campaigns(self, date_from, date_to):
        conn = self._get_connection()
        
        try:
            query = """
                SELECT 
                    campaign,
                    COALESCE(SUM(clicks), 0) as clicks,
                    COALESCE(SUM(conversions), 0) as conversions,
                    COALESCE(SUM(cost), 0) as cost,
                    COALESCE(SUM(revenue), 0) as revenue,
                    COALESCE(SUM(revenue - cost), 0) as profit,
                    CASE 
                        WHEN SUM(cost) > 0 THEN ((SUM(revenue) - SUM(cost)) / SUM(cost) * 100)
                        ELSE 0 
                    END as roi,
                    CASE 
                        WHEN SUM(clicks) > 0 THEN (SUM(conversions) / SUM(clicks) * 100)
                        ELSE 0 
                    END as cr,
                    CASE 
                        WHEN SUM(clicks) > 0 THEN (SUM(revenue) / SUM(clicks))
                        ELSE 0 
                    END as epc
                FROM traffic_stats
                WHERE date BETWEEN ? AND ?
                GROUP BY campaign
                ORDER BY revenue DESC
            """
            
            df = pd.read_sql_query(query, conn, params=(date_from, date_to))
            return df.to_dict('records') if not df.empty else []
        
        except Exception as e:
            print(f"Error in get_all_campaigns: {str(e)}")
            return []
        finally:
            conn.close()
    
    def get_campaign_by_name(self, campaign_name, date_from, date_to):
        conn = self._get_connection()
        
        try:
            query = """
                SELECT 
                    campaign,
                    COALESCE(SUM(clicks), 0) as clicks,
                    COALESCE(SUM(conversions), 0) as conversions,
                    COALESCE(SUM(cost), 0) as cost,
                    COALESCE(SUM(revenue), 0) as revenue,
                    COALESCE(SUM(revenue - cost), 0) as profit,
                    CASE 
                        WHEN SUM(cost) > 0 THEN ((SUM(revenue) - SUM(cost)) / SUM(cost) * 100)
                        ELSE 0 
                    END as roi
                FROM traffic_stats
                WHERE campaign = ? AND date BETWEEN ? AND ?
                GROUP BY campaign
            """
            
            cursor = conn.cursor()
            cursor.execute(query, (campaign_name, date_from, date_to))
            row = cursor.fetchone()
            
            if row:
                return {
                    'campaign': row[0],
                    'clicks': int(row[1] or 0),
                    'conversions': int(row[2] or 0),
                    'cost': row[3] or 0,
                    'revenue': row[4] or 0,
                    'profit': row[5] or 0,
                    'roi': row[6] or 0
                }
            return None
        
        except Exception as e:
            print(f"Error in get_campaign_by_name: {str(e)}")
            return None
        finally:
            conn.close()
    
    def get_campaigns_by_path(self, date_from, date_to):
        conn = self._get_connection()
        
        try:
            query = """
                SELECT 
                    campaign,
                    path,
                    COALESCE(SUM(clicks), 0) as clicks,
                    COALESCE(SUM(conversions), 0) as conversions,
                    COALESCE(SUM(cost), 0) as cost,
                    COALESCE(SUM(revenue), 0) as revenue,
                    COALESCE(SUM(revenue - cost), 0) as profit,
                    CASE 
                        WHEN SUM(cost) > 0 THEN ((SUM(revenue) - SUM(cost)) / SUM(cost) * 100)
                        ELSE 0 
                    END as roi
                FROM traffic_stats
                WHERE date BETWEEN ? AND ?
                GROUP BY campaign, path
                ORDER BY revenue DESC
            """
            
            df = pd.read_sql_query(query, conn, params=(date_from, date_to))
            return df.to_dict('records') if not df.empty else []
        
        except Exception as e:
            print(f"Error in get_campaigns_by_path: {str(e)}")
            return []
        finally:
            conn.close()
    
    def get_top_bundles(self, limit=9, date_from=None, date_to=None):
        conn = self._get_connection()
        
        try:
            if date_from and date_to:
                query = """
                    SELECT 
                        campaign,
                        offer,
                        path,
                        lander,
                        os,
                        COALESCE(SUM(clicks), 0) as clicks,
                        COALESCE(SUM(conversions), 0) as conversions,
                        COALESCE(SUM(cost), 0) as cost,
                        COALESCE(SUM(revenue), 0) as revenue,
                        COALESCE(SUM(revenue - cost), 0) as profit,
                        CASE 
                            WHEN SUM(cost) > 0 THEN ((SUM(revenue) - SUM(cost)) / SUM(cost) * 100)
                            ELSE 0 
                        END as roi,
                        CASE 
                            WHEN SUM(clicks) > 0 THEN (SUM(conversions) / SUM(clicks) * 100)
                            ELSE 0 
                        END as cr
                    FROM traffic_stats
                    WHERE date BETWEEN ? AND ?
                    GROUP BY campaign, offer, path, lander, os
                    ORDER BY revenue DESC
                    LIMIT ?
                """
                df = pd.read_sql_query(query, conn, params=(date_from, date_to, limit))
            else:
                query = """
                    SELECT 
                        campaign,
                        offer,
                        path,
                        lander,
                        os,
                        COALESCE(SUM(clicks), 0) as clicks,
                        COALESCE(SUM(conversions), 0) as conversions,
                        COALESCE(SUM(cost), 0) as cost,
                        COALESCE(SUM(revenue), 0) as revenue,
                        COALESCE(SUM(revenue - cost), 0) as profit,
                        CASE 
                            WHEN SUM(cost) > 0 THEN ((SUM(revenue) - SUM(cost)) / SUM(cost) * 100)
                            ELSE 0 
                        END as roi,
                        CASE 
                            WHEN SUM(clicks) > 0 THEN (SUM(conversions) / SUM(clicks) * 100)
                            ELSE 0 
                        END as cr
                    FROM traffic_stats
                    GROUP BY campaign, offer, path, lander, os
                    ORDER BY revenue DESC
                    LIMIT ?
                """
                df = pd.read_sql_query(query, conn, params=(limit,))
            
            return df.to_dict('records') if not df.empty else []
        
        except Exception as e:
            print(f"Error in get_top_bundles: {str(e)}")
            return []
        finally:
            conn.close()
    
    def raw_query(self, query, params=None):
        conn = self._get_connection()
        
        try:
            df = pd.read_sql_query(query, conn, params=params or ())
            return df
        except Exception as e:
            print(f"Error in raw_query: {str(e)}")
            return pd.DataFrame()
        finally:
            conn.close()