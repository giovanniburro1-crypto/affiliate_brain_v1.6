import sqlite3
import pandas as pd


class BotAnalysisEngine:
    
    def __init__(self, db):
        self.db = db
        self.bot_rules = {
            'scale_roi_min': 30.0,
            'scale_profit_min': 100.0,
            'scale_clicks_min': 100,
            'stop_roi_max': -20.0,
            'stop_loss_min': 50.0,
            'stop_clicks_min': 50,
        }
    
    def find_scale_candidates(self, date_from, date_to, limit=5):
        try:
            campaigns = self.db.get_all_campaigns(date_from, date_to)
            
            scale_list = []
            for camp in campaigns:
                if (camp.get('roi', 0) >= self.bot_rules['scale_roi_min'] and 
                    camp.get('profit', 0) >= self.bot_rules['scale_profit_min'] and
                    camp.get('clicks', 0) >= self.bot_rules['scale_clicks_min']):
                    scale_list.append(camp)
            
            return sorted(scale_list, key=lambda x: x.get('roi', 0), reverse=True)[:limit]
        
        except Exception as e:
            print(f"Error in find_scale_candidates: {str(e)}")
            return []
    
    def find_stop_candidates(self, date_from, date_to, limit=5):
        try:
            campaigns = self.db.get_all_campaigns(date_from, date_to)
            
            stop_list = []
            for camp in campaigns:
                roi = camp.get('roi', 0)
                profit = camp.get('profit', 0)
                clicks = camp.get('clicks', 0)
                
                if (roi <= self.bot_rules['stop_roi_max'] and 
                    clicks >= self.bot_rules['stop_clicks_min']):
                    loss = abs(profit) if profit < 0 else 0
                    camp['loss'] = loss
                    stop_list.append(camp)
            
            return sorted(stop_list, key=lambda x: x.get('loss', 0), reverse=True)[:limit]
        
        except Exception as e:
            print(f"Error in find_stop_candidates: {str(e)}")
            return []
    
    def get_campaign_analysis(self, campaign_name, date_from, date_to):
        try:
            camp = self.db.get_campaign_by_name(campaign_name, date_from, date_to)
            
            if not camp:
                return None
            
            roi = camp.get('roi', 0)
            
            analysis = {
                'campaign': camp,
                'recommendation': self._get_recommendation(roi, camp.get('profit', 0), camp.get('clicks', 0)),
                'roi_status': 'SCALE' if roi >= 30 else 'HOLD' if roi >= 0 else 'STOP'
            }
            
            return analysis
        
        except Exception as e:
            print(f"Error in get_campaign_analysis: {str(e)}")
            return None
    
    def _get_recommendation(self, roi, profit, clicks):
        if roi >= 30 and profit >= 100 and clicks >= 100:
            return "🟢 SCALE: Excellent ROI, increase budget"
        elif roi >= 10 and profit >= 50:
            return "🟡 GROW: Good performance, monitor"
        elif roi >= 0:
            return "🔵 HOLD: Neutral, keep testing"
        elif roi > -20:
            return "🟠 WATCH: Negative ROI, reduce budget"
        else:
            return "🔴 STOP: Poor performance, pause campaign"
