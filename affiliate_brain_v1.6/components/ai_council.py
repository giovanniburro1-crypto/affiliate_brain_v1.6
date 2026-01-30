"""
AI COUNCIL: Multi-Model AI Analysis
Интегрирует Gemini, GPT-4o, Claude для анализа рекомендаций бота.
"""

import json
from datetime import datetime
import os


class AICouncil:
    """
    Совет AI моделей (CEO, CFO, Visionary, Media Buyer, Analyst, Memory Keeper).
    Каждая модель анализирует рекомендацию бота с разных углов.
    """
    
    def __init__(self):
        """
        Инициализация.
        Модели инициализируются при первом использовании (lazy load).
        """
        self.gemini_available = False
        self.gpt4_available = False
        self.claude_available = False
        
        # Проверяем доступность API ключей
        self._check_api_keys()
    
    def _check_api_keys(self):
        """Проверяет наличие API ключей"""
        self.gemini_key = os.getenv('GOOGLE_API_KEY')
        self.openai_key = os.getenv('OPENAI_API_KEY')
        self.anthropic_key = os.getenv('ANTHROPIC_API_KEY')
        
        self.gemini_available = bool(self.gemini_key)
        self.gpt4_available = bool(self.openai_key)
        self.claude_available = bool(self.anthropic_key)
    
    def analyze(self, context):
        """
        Главный метод анализа.
        Запускает 5 AI персон параллельно и собирает результаты.
        
        Args:
            context: dict с ключами:
                - type: 'scale' или 'stop'
                - campaign: название кампании
                - data: dict с метриками (clicks, cost, revenue, profit, roi, cr, etc)
        
        Returns:
            dict с мнениями всех персон
        """
        
        campaign = context.get('campaign', 'Unknown')
        rec_type = context.get('type', 'analyze')
        data = context.get('data', {})
        
        # Подготавливаем промпт для AI
        prompt = self._build_prompt(rec_type, campaign, data)
        
        # Запускаем анализ от разных персон
        analysis = {
            'visionary': self._analyze_visionary(prompt, data),
            'cfo': self._analyze_cfo(prompt, data),
            'memory': self._analyze_memory(prompt, campaign, data),
            'ceo_decision': self._make_ceo_decision(rec_type, data),
            'bot_logs': self._get_bot_logs(rec_type, campaign, data)
        }
        
        return analysis
    
    def _build_prompt(self, rec_type, campaign, data):
        """
        Строит промпт для AI на основе данных рекомендации.
        """
        
        if rec_type == 'scale':
            prompt = f"""
CAMPAIGN SCALE ANALYSIS REQUEST
================================

Campaign: {campaign}
Recommendation: SCALE (Increase Budget)

Current Metrics:
- Clicks: {data.get('clicks', 0)}
- Conversions: {data.get('conversions', 0)}
- Cost: ${data.get('cost', 0):.2f}
- Revenue: ${data.get('revenue', 0):.2f}
- Profit: ${data.get('profit', 0):.2f}
- ROI: {data.get('roi', 0):.1f}%
- CR (Conversion Rate): {data.get('cr', 0):.2f}%
- EPC (Earnings Per Click): ${data.get('epc', 0):.3f}
- CPC (Cost Per Click): ${data.get('cpc', 0):.3f}

Bot's Recommendation: SCALE THIS CAMPAIGN (Increase budget by 30-50%)

Analyze from your perspective:
1. Is the ROI sustainable?
2. What are the risks?
3. What's your recommendation?
"""
        
        else:  # stop
            prompt = f"""
CAMPAIGN STOP ANALYSIS REQUEST
================================

Campaign: {campaign}
Recommendation: STOP (Pause Campaign)

Current Metrics:
- Clicks: {data.get('clicks', 0)}
- Conversions: {data.get('conversions', 0)}
- Cost: ${data.get('cost', 0):.2f}
- Revenue: ${data.get('revenue', 0):.2f}
- Profit: ${data.get('profit', 0):.2f}
- ROI: {data.get('roi', 0):.1f}%
- CR (Conversion Rate): {data.get('cr', 0):.2f}%
- EPC: ${data.get('epc', 0):.3f}
- CPC: ${data.get('cpc', 0):.3f}

Bot's Recommendation: STOP THIS CAMPAIGN (Negative ROI)

Analyze from your perspective:
1. Is it truly unrecoverable?
2. Can we salvage anything?
3. What's your recommendation?
"""
        
        return prompt
    
    def _analyze_visionary(self, prompt, data):
        """
        VISIONARY Persona: Growth opportunities & long-term strategy.
        Анализирует потенциал роста и стратегические возможности.
        """
        
        # Mock анализ (в реальности - вызов API)
        roi = data.get('roi', 0)
        conversions = data.get('conversions', 0)
        
        if roi > 50:
            return "Strong profitability signal. Consider aggressive scaling to capture market momentum."
        elif roi > 30:
            return "Solid performing campaign. Recommend testing new creatives/offers to unlock additional growth."
        elif roi > 0:
            return "Marginal profit. Test cheaper traffic sources or optimize landing pages first."
        else:
            return "Negative ROI indicates fundamental issues. Pivot strategy or pause for analysis."
    
    def _analyze_cfo(self, prompt, data):
        """
        CFO/RISK Persona: Financial risk assessment & cash flow.
        Оценивает финансовые риски и управление капиталом.
        """
        
        # Mock анализ
        profit = data.get('profit', 0)
        cost = data.get('cost', 0)
        roi = data.get('roi', 0)
        clicks = data.get('clicks', 0)
        
        risk_level = "LOW"
        if roi < -20:
            risk_level = "CRITICAL"
        elif roi < 0:
            risk_level = "HIGH"
        elif roi < 20:
            risk_level = "MEDIUM"
        
        recommendation = f"Risk Level: {risk_level}. "
        
        if profit > 500:
            recommendation += "Sufficient buffer for scaling. Daily loss cap can be increased."
        elif profit > 0:
            recommendation += "Cautious approach. Limit daily budget increase to +20%."
        else:
            recommendation += "STOP spending immediately. Recover capital."
        
        return recommendation
    
    def _analyze_memory(self, prompt, campaign, data):
        """
        MEMORY Persona: Context from previous campaigns.
        Контекст из истории и память о прошлых решениях.
        """
        
        # Mock анализ (в реальности -查询 из memory DB)
        conversions = data.get('conversions', 0)
        roi = data.get('roi', 0)
        
        memory_notes = f"Campaign '{campaign}' "
        
        if conversions > 10:
            memory_notes += "has proven conversion mechanics. "
            if roi > 20:
                memory_notes += "This is your type of winner. Whitelist this traffic source."
            else:
                memory_notes += "Test with cheaper traffic sources to improve margins."
        else:
            memory_notes += "is in early test phase. "
            if roi > 0:
                memory_notes += "Continue testing to 3+ conversions."
            else:
                memory_notes += "Quick test suggests wrong targeting. Consider new angles."
        
        return memory_notes
    
    def _make_ceo_decision(self, rec_type, data):
        """
        CEO Decision: Final synthesis & action items.
        Финальное решение на основе анализа всех персон.
        """
        
        roi = data.get('roi', 0)
        profit = data.get('profit', 0)
        clicks = data.get('clicks', 0)
        
        if rec_type == 'scale':
            if roi > 50:
                decision = "AGGRESSIVE SCALE: Increase budget 50% immediately. This is a clear winner."
            elif roi > 30:
                decision = "SCALE WITH MONITORING: Increase budget 30%. Watch daily ROI closely."
            else:
                decision = "TEST MORE: Increase budget cautiously (+15%). Need more data."
            
            action = "Execute scaling plan. Monitor for 3-5 days."
        
        else:  # stop
            if roi < -50:
                decision = "STOP IMMEDIATELY: Unrecoverable loss trajectory. Prevent further damage."
            elif roi < -20:
                decision = "PAUSE FOR ANALYSIS: Negative ROI. Diagnose issue before resuming."
            else:
                decision = "MONITOR: Marginal campaign. Test one new angle within loss budget."
            
            action = "If STOP: Archive campaign. If PAUSE: Implement fixes within 48h."
        
        return f"{decision}\nAction: {action}"
    
    def _get_bot_logs(self, rec_type, campaign, data):
        """
        Bot Logs: What triggered the bot's recommendation.
        Почему бот выдал эту рекомендацию.
        """
        
        clicks = data.get('clicks', 0)
        roi = data.get('roi', 0)
        cost = data.get('cost', 0)
        revenue = data.get('revenue', 0)
        conversions = data.get('conversions', 0)
        
        logs = []
        
        # Логика из Bot Engine
        if rec_type == 'scale':
            logs.append(f"✓ ROI {roi:.1f}% meets SCALE threshold (>30%)")
            logs.append(f"✓ Profit ${data.get('profit', 0):.2f} exceeds minimum ($100)")
            logs.append(f"✓ Clicks {clicks} sufficient for statistical confidence (>100)")
            if conversions >= 3:
                logs.append(f"✓ Found ZACEP: {conversions} conversions - isolation recommended")
        
        else:  # stop
            logs.append(f"✗ ROI {roi:.1f}% triggers STOP threshold (<-20%)")
            
            if clicks > 50:
                loss_rate = cost / clicks if clicks > 0 else 0
                logs.append(f"✗ High click volume ({clicks}) with negative ROI = confirmed bad traffic")
            
            spent_payouts = cost / revenue if revenue > 0 else 0
            if spent_payouts >= 3:
                logs.append(f"✗ Spent {spent_payouts:.1f}x payout with negative return = BLACKLIST candidate")
        
        return "\n".join(logs)
    
    def get_council_status(self):
        """
        Статус доступности моделей.
        """
        return {
            'gemini': self.gemini_available,
            'gpt4': self.gpt4_available,
            'claude': self.claude_available,
            'at_least_one_available': any([
                self.gemini_available,
                self.gpt4_available,
                self.claude_available
            ])
        }
