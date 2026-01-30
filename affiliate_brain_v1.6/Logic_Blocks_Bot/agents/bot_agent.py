import sqlite3
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Tuple, Optional

# Добавляем путь к Logic_Blocks для импорта
BASE_DIR = Path(__file__).parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

# Импортируем ВСЮ ЛОГИКУ пользователя (ВСЕ 7 блоков)
from Logic_Blocks.block_1_base import AffiliateKnowledgeBase
from Logic_Blocks.block_2_optimize import AffiliateOptimizationEngine
from Logic_Blocks.block_3_crisis import AffiliateBlacklistEngine
from Logic_Blocks.block_4_volatility import AffiliateVolatilityPhase4
from Logic_Blocks.block_5_scale import AffiliateExperimentsPhase5
from Logic_Blocks.block_6_payouts import AffiliatePayoutEnginePhase6
from Logic_Blocks.block_7_analytics import AffiliateAnalyticsEngine

class BotAgent:
    """Bot Agent для анализа кампаний и рекомендаций"""
    
    def __init__(self, db_path: str, logic_blocks_path: str):
        """
        Args:
            db_path: путь к Affiliate_Data_Core.db
            logic_blocks_path: путь к Logic_Blocks_Bot/
        """
        self.db_path = db_path
        self.logic_blocks_path = Path(logic_blocks_path)
        self.conn = None
        self.cursor = None
        self.rules = {}
        self.patterns = {}
        self.weights = {}
        
        # 🧠 Инициализируем ВСЮ ЛОГИКУ пользователя (ВСЕ 7 блоков)
        self.knowledge_base = AffiliateKnowledgeBase()      # Блок 1: Stop Loss
        self.optimizer = AffiliateOptimizationEngine()      # Блок 2: Optimize
        self.blacklist = AffiliateBlacklistEngine()         # Блок 3: Blacklist
        self.volatility = AffiliateVolatilityPhase4()       # Блок 4: Volatility
        self.scaler = AffiliateExperimentsPhase5()          # Блок 5: Scaling
        self.payouts = AffiliatePayoutEnginePhase6()        # Блок 6: Payouts
        self.analytics = AffiliateAnalyticsEngine()         # Блок 7: Analytics
        
        self._load_config()
        self._connect_db()
    
    def _load_config(self):
        """Загружает конфиги из JSON файлов"""
        try:
            # Загружаем rules
            rules_path = self.logic_blocks_path / "01_Rules" / "core_rules.json"
            if rules_path.exists():
                with open(rules_path) as f:
                    self.rules = json.load(f)
        except Exception as e:
            print(f"Warning: не удалось загрузить rules: {e}")
            self.rules = {"killer_rules": {}, "scaler_rules": {}}
        
        try:
            # Загружаем weights
            weights_path = self.logic_blocks_path / "05_Learning" / "model_weights.json"
            if weights_path.exists():
                with open(weights_path) as f:
                    self.weights = json.load(f)
        except Exception as e:
            print(f"Warning: не удалось загрузить weights: {e}")
            self.weights = {}
    
    def _connect_db(self):
        """Подключается к БД"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
    
    def close(self):
        """Закрывает БД"""
        if self.conn:
            self.conn.close()
    
    def analyze_period(
        self, 
        period_days: int = 7, 
        date_from: str = None, 
        date_to: str = None,
        limit: int = 20
    ) -> List[Dict]:
        """
        Главный метод: анализирует кампании за период
        
        Args:
            period_days: 7, 14 или 30 дней (если date_from/date_to не указаны)
            date_from: начальная дата в формате YYYY-MM-DD
            date_to: конечная дата в формате YYYY-MM-DD
            limit: сколько TOP кампаний вернуть
        
        Returns:
            Список кампаний с вердиктами
        """
        campaigns = self._get_campaigns_for_period(period_days, date_from, date_to)
        
        if not campaigns:
            return []
        
        results = []
        for campaign in campaigns:
            analysis = self._analyze_single_campaign(campaign, period_days, date_from, date_to)
            results.append(analysis)
        
        # Сортируем по bot_score и возвращаем TOP
        results = sorted(results, key=lambda x: x.get("bot_score", 0), reverse=True)
        return results[:limit]
    
    def _get_campaigns_for_period(self, period_days: int, date_from: str = None, date_to: str = None) -> List[Dict]:
        """Получает все кампании за период"""
        # Если указаны конкретные даты - используем их
        if date_from and date_to:
            start_date = date_from
            end_date = date_to
        else:
            # Иначе используем period_days от последней даты в БД
            self.cursor.execute("SELECT MAX(date) FROM traffic_stats")
            max_date_str = self.cursor.fetchone()[0]
            if not max_date_str:
                return []
            
            end_date = datetime.strptime(max_date_str, '%Y-%m-%d').date()
            start_date = end_date - timedelta(days=period_days - 1)
        
        query = """
            SELECT DISTINCT 
                campaign_id, campaign, traffic_source, token1
            FROM traffic_stats
            WHERE date BETWEEN ? AND ?
            ORDER BY campaign_id
        """
        
        self.cursor.execute(query, (start_date, end_date))
        rows = self.cursor.fetchall()
        
        campaigns = []
        for row in rows:
            campaigns.append({
                "campaign_id": row[0],
                "campaign": row[1],
                "traffic_source": row[2],
                "token1": row[3]
            })
        
        return campaigns
    

    def _generate_reasoning(self, verdict: str, metrics: Dict, stability: Dict, confidence: float, roi_history: List[float] = None, insights: str = "") -> str:
        """
        Генерирует компактное объяснение в новом формате
        Формат:
        Line 1: VERDICT    volatility X%    data for Y days  Z+/ W-
        Line 2: ↑/↓  trend: last 3 days    X%, Y%, Z%
        Line 3+: best/worst insights
        """
        volatility = stability.get('volatility_score', 0)
        trend = stability.get('trend', 'UNKNOWN')
        
        # Если нет истории - упрощенная логика
        if not roi_history or len(roi_history) < 2:
            return f"{verdict}    volatility {volatility:.0f}%    insufficient data"
        
        total_days = len(roi_history)
        days_positive = sum(1 for r in roi_history if r >= 0)
        days_negative = total_days - days_positive
        
        # Line 1: VERDICT + volatility + data summary
        line1 = f"{verdict}    volatility {volatility:.0f}%    data for {total_days} days  {days_positive}+/ {days_negative}-"
        
        # Line 2: Trend с символом
        trend_symbol = "→"
        trend_name = "stable"
        if trend == "UPWARD":
            trend_symbol = "↑"
            trend_name = "growth"
        elif trend == "DOWNWARD":
            trend_symbol = "↓"
            trend_name = "decline"
        
        # Последние 3 дня
        last_days = roi_history[-3:] if len(roi_history) >= 3 else roi_history[-2:]
        last_days_str = ", ".join([f"{r:.0f}%" for r in last_days])
        
        line2 = f"{trend_symbol}  {trend_name}: last {len(last_days)} days    {last_days_str}"
        
        # Объединяем
        reasoning = f"{line1}\n{line2}"
        
        # Добавляем инсайты (best/worst) если найдены
        if insights:
            reasoning += f"\n{insights}"
        
        return reasoning


    def _analyze_single_campaign(self, campaign: Dict, period_days: int, date_from: str = None, date_to: str = None) -> Dict:
        """
        Анализирует одну кампанию с ВЗВЕШЕННЫМ подходом
        Цель: максимизация профита (сохранение или рост)
        """
        campaign_id = campaign["campaign_id"]
        
        # Получаем метрики
        metrics = self._calculate_metrics(campaign_id, period_days, date_from, date_to)
        
        # Рассчитываем стабильность
        stability = self._calculate_stability(campaign_id, period_days, date_from, date_to)
        
        # Получаем историю ROI для детального анализа
        roi_history = self._get_roi_history(campaign_id, period_days, date_from, date_to)
        
        # Рассчитываем confidence
        confidence = self._calculate_confidence(metrics, stability)
        
        # Рассчитываем bot_score
        bot_score = self._calculate_bot_score(metrics, stability, confidence)
        
        # 🧠 ВЗВЕШЕННОЕ РЕШЕНИЕ: опрашиваем ВСЕ блоки
        final_verdict = self._weighted_decision(metrics, stability, roi_history, confidence)
        
        # Ищем инсайты (драйверы + проблемы) в БД
        insights = self._find_problems(campaign_id, period_days, date_from, date_to)
        
        # Генерируем УМНОЕ reasoning на основе блока 7
        reasoning = self._generate_reasoning(final_verdict, metrics, stability, confidence, roi_history, insights)
        
        return {
            "campaign_id": campaign_id,
            "campaign": campaign["campaign"],
            "traffic_source": campaign["traffic_source"],
            "token1": campaign.get("token1", ""),
            "verdict": final_verdict,
            "reasoning": reasoning,
            "confidence": round(confidence, 1),
            "bot_score": round(bot_score, 1),
            "roi": round(metrics.get("roi", 0), 1),
            "profit": round(metrics.get("profit", 0), 2),
            "spend": round(metrics.get("spend", 0), 2),
            "clicks": metrics.get("clicks", 0),
            "conversions": metrics.get("conversions", 0),
            "stability": {
                "trend": stability.get("trend", "UNKNOWN"),
                "days_stable": stability.get("days_stable", 0),
                "volatility_score": round(stability.get("volatility_score", 0), 1)
            },
            "metrics": metrics
        }
    
    def _calculate_metrics(self, campaign_id: str, period_days: int, date_from: str = None, date_to: str = None) -> Dict:
        """Вычисляет метрики кампании"""
        # Если указаны конкретные даты - используем их
        if date_from and date_to:
            start_date = date_from
            end_date = date_to
        else:
            # Иначе используем period_days от последней даты в БД
            self.cursor.execute("SELECT MAX(date) FROM traffic_stats")
            max_date_str = self.cursor.fetchone()[0]
            if not max_date_str:
                return {"roi": 0, "profit": 0, "spend": 0, "conversions": 0}
            
            end_date = datetime.strptime(max_date_str, '%Y-%m-%d').date()
            start_date = end_date - timedelta(days=period_days - 1)
        
        query = """
            SELECT 
                SUM(cost) as total_spend,
                SUM(clicks) as total_clicks,
                SUM(revenue) as total_revenue,
                COUNT(DISTINCT date) as days_active
            FROM traffic_stats
            WHERE campaign_id = ? AND date BETWEEN ? AND ?
        """
        
        self.cursor.execute(query, (campaign_id, start_date, end_date))
        row = self.cursor.fetchone()
        
        if not row:
            return {"roi": 0, "profit": 0, "spend": 0, "conversions": 0}
        
        spend = row[0] or 0
        clicks = row[1] or 0
        revenue = row[2] or 0
        days_active = row[3] or 1
        
        # Считаем конверсии (количество строк с revenue > 0)
        conversions_query = """
            SELECT COUNT(*) 
            FROM traffic_stats
            WHERE campaign_id = ? AND date BETWEEN ? AND ? AND revenue > 0
        """
        self.cursor.execute(conversions_query, (campaign_id, start_date, end_date))
        conversions = self.cursor.fetchone()[0] or 0
        
        profit = revenue - spend
        roi = ((profit / spend) * 100) if spend > 0 else 0
        
        epc = (revenue / clicks) if clicks > 0 else 0
        cpc = (spend / clicks) if clicks > 0 else 0
        cr = (conversions / clicks * 100) if clicks > 0 else 0
        cpa = (spend / conversions) if conversions > 0 else 0
        
        return {
            "spend": spend,
            "clicks": clicks,
            "conversions": conversions,
            "revenue": revenue,
            "profit": profit,
            "roi": roi,
            "epc": epc,
            "cpc": cpc,
            "cpa": cpa,
            "cr": cr,
            "days_active": days_active
        }
    
    def _weighted_decision(self, metrics: Dict, stability: Dict, roi_history: List[float], confidence: float) -> str:
        """
        🧠 ВЗВЕШЕННОЕ РЕШЕНИЕ - цель: максимум профита
        
        Каждый блок даёт рекомендацию + вес (важность).
        Финальное решение = что даст больше профита (или сохранит его).
        
        ВСЕ 7 БЛОКОВ ИНТЕГРИРОВАНЫ:
        1. Блок 1 (Stop Loss) - защита от катастрофы (вес 1.0 - КРИТИЧНО)
        2. Блок 3 (Blacklist) - защита от слива (вес 0.9)
        3. Блок 6 (Payouts) - защита "зацепа" + blacklist по выплатам (вес 0.85)
        4. Блок 5 (Scaling) - рост профита (вес 0.8)
        5. Блок 4 (Volatility) - риск-менеджмент (вес 0.7)
        6. Блок 2 (Optimize) - оптимизация ставок/трафика (вес 0.5)
        7. Блок 7 (Analytics) - расчёт метрик (не голосует)
        
        Returns:
            STOP | SCALE | OPTIMIZE | CONTINUE
        """
        votes = {}
        
        # 1. БЛОК 1: Stop Loss (КРИТИЧНО - защита профита)
        stop_check = self._apply_block_1(metrics)
        if stop_check == "STOP":
            # STOP всегда приоритетен - теряем профит прямо сейчас
            votes["block_1"] = {
                "verdict": "STOP",
                "weight": 1.0,
                "reason": "Критическая защита: слив превысил лимит",
                "expected_profit_impact": -999  # Катастрофа
            }
        else:
            votes["block_1"] = {
                "verdict": "CONTINUE",
                "weight": 1.0,
                "reason": "Stop Loss не сработал",
                "expected_profit_impact": 0
            }
        
        # Если STOP - сразу возвращаем, не проверяем другие блоки
        if votes["block_1"]["verdict"] == "STOP":
            return "STOP"
        
        # 2. БЛОК 3: Blacklist (высокий вес - защита от слива)
        clicks = metrics.get("clicks", 0)
        roi = metrics.get("roi", 0)
        spend = metrics.get("spend", 0)
        
        blacklist_check = self.blacklist.analyze_source_for_blacklist(clicks, roi, spend)
        if blacklist_check["action"] == "EXCLUDE (Blacklist)":
            # Источник в черном списке - теряем весь профит
            votes["block_3"] = {
                "verdict": "STOP",
                "weight": 0.9,
                "reason": f"Blacklist: {blacklist_check['reason']}",
                "expected_profit_impact": -spend  # Теряем все траты
            }
            # Blacklist = почти STOP, возвращаем сразу
            return "STOP"
        else:
            votes["block_3"] = {
                "verdict": "CONTINUE",
                "weight": 0.9,
                "reason": "Источник не в Blacklist",
                "expected_profit_impact": 0
            }
        
        # 3. БЛОК 5: Scaling (высокий вес - потенциал роста профита)
        scale_check = self._apply_block_5(metrics)
        if scale_check == "SCALE":
            # Оцениваем потенциальный рост профита при скейлинге
            current_profit = metrics.get("profit", 0)
            expected_profit_increase = current_profit * 0.4  # +40% при скейлинге
            
            votes["block_5"] = {
                "verdict": "SCALE",
                "weight": 0.8,
                "reason": "Высокий ROI + прибыль, можно разгонять",
                "expected_profit_impact": expected_profit_increase
            }
        else:
            votes["block_5"] = {
                "verdict": "HOLD",
                "weight": 0.8,
                "reason": "Условия для скейлинга не выполнены",
                "expected_profit_impact": 0
            }
        
        # 4. БЛОК 4: Volatility (средний вес - риск-менеджмент)
        volatility = stability.get("volatility_score", 0)
        
        # Используем ТВОЙ блок 4 для анализа волатильности
        volatility_check = self.volatility.analyze_volatility_and_budget(roi_history, spend)
        
        if volatility_check["action"] == "INCREASE BUDGET (Volatility Logic)":
            # Несмотря на волатильность, средний ROI хороший
            current_profit = metrics.get("profit", 0)
            expected_gain = current_profit * 0.2  # +20% при увеличении бюджета
            
            votes["block_4"] = {
                "verdict": "SCALE",
                "weight": 0.7,
                "reason": f"Средний ROI хороший несмотря на скачки",
                "expected_profit_impact": expected_gain
            }
        elif volatility > 40:
            # Высокая волатильность = риск
            current_profit = metrics.get("profit", 0)
            risk_loss = current_profit * (volatility / 100) * 0.3
            
            votes["block_4"] = {
                "verdict": "OPTIMIZE",
                "weight": 0.7,
                "reason": f"Волатильность {volatility:.0f}% - нужна оптимизация",
                "expected_profit_impact": -risk_loss
            }
        else:
            votes["block_4"] = {
                "verdict": "CONTINUE",
                "weight": 0.7,
                "reason": "Волатильность в норме",
                "expected_profit_impact": 0
            }
        
        # 5. БЛОК 6: Payouts (высокий вес - защита "зацепа")
        profit = metrics.get("profit", 0)
        conversions = metrics.get("conversions", 0)
        
        # Предполагаемый payout (можно сделать динамическим позже)
        estimated_payout = 10.0  # $10 по умолчанию
        
        # Проверка защиты "зацепа"
        has_profit = profit > 0
        zacep_check = self.payouts.zacep_protection_strategy(has_profit)
        
        if has_profit:
            # Есть профит = защищаем "зацеп", не трогаем
            votes["block_6"] = {
                "verdict": "CONTINUE",  # Не трогать работающее!
                "weight": 0.85,
                "reason": "Защита зацепа: есть профит, не трогаем",
                "expected_profit_impact": profit * 0.1  # Риск потери 10% если будем менять
            }
        else:
            # Нет профита = проверяем blacklist по выплатам
            payout_blacklist = self.payouts.calculate_blacklist_threshold_by_payout(
                estimated_payout, spend, roi / 100
            )
            
            if "BLACKLIST" in payout_blacklist["action"]:
                votes["block_6"] = {
                    "verdict": "STOP",
                    "weight": 0.85,
                    "reason": f"Payouts Blacklist: {payout_blacklist['reason']}",
                    "expected_profit_impact": -spend * 0.5  # Теряем половину трат
                }
            else:
                votes["block_6"] = {
                    "verdict": "CONTINUE",
                    "weight": 0.85,
                    "reason": "Накопление данных по выплатам",
                    "expected_profit_impact": 0
                }
        
        # 6. БЛОК 2: Optimize (низкий вес - не критично)
        days_active = metrics.get("days_active", 0)
        cpc = metrics.get("cpc", 0)
        epc = metrics.get("epc", 0)
        
        # Проверяем стратегию ставок
        bid_strategy = self.optimizer.determine_bid_strategy(epc, cpc, days_active)
        
        if bid_strategy["strategy"] == "Aggressive" and epc > cpc * 1.1:
            # Можно агрессивно оптимизировать ставки
            potential_gain = profit * 0.15  # +15% при оптимизации ставок
            
            votes["block_2"] = {
                "verdict": "OPTIMIZE",
                "weight": 0.5,
                "reason": f"Агрессивная оптимизация: EPC ${epc:.3f} > CPC ${cpc:.3f}",
                "expected_profit_impact": potential_gain
            }
        else:
            votes["block_2"] = {
                "verdict": "CONTINUE",
                "weight": 0.5,
                "reason": "Оптимизация не требуется или рано",
                "expected_profit_impact": 0
            }
        
        # 7. Подсчитываем взвешенные голоса
        # Приоритет: что даст больше профита или защитит текущий
        best_verdict = self._calculate_best_verdict(votes, metrics)
        
        return best_verdict
    
    def _calculate_best_verdict(self, votes: Dict, metrics: Dict) -> str:
        """
        Рассчитывает лучший вердикт на основе взвешенного голосования
        Цель: максимум профита (рост или защита)
        """
        # Суммируем impact по вердиктам
        verdict_scores = {}
        
        for block_name, vote in votes.items():
            verdict = vote["verdict"]
            weight = vote["weight"]
            impact = vote["expected_profit_impact"]
            
            if verdict not in verdict_scores:
                verdict_scores[verdict] = {"total_impact": 0, "total_weight": 0, "votes": []}
            
            verdict_scores[verdict]["total_impact"] += impact * weight
            verdict_scores[verdict]["total_weight"] += weight
            verdict_scores[verdict]["votes"].append(block_name)
        
        # Находим вердикт с максимальным взвешенным impact
        best_verdict = max(verdict_scores.items(), key=lambda x: x[1]["total_impact"])
        
        return best_verdict[0]
    
    def _apply_block_1(self, metrics: Dict) -> str:
        """
        Block 1: Stop Loss Logic - ИСПОЛЬЗУЕМ ЛОГИКУ ПОЛЬЗОВАТЕЛЯ
        Правило: 2 выплаты без лидов = STOP
        """
        spend = metrics.get("spend", 0)
        conversions = metrics.get("conversions", 0)
        
        # Средний payout = $10 (можно настроить)
        # TODO: брать реальный payout из БД или конфига
        estimated_payout = 10.0
        
        # Используем ТВОЙ блок 1
        stop_loss_check = self.knowledge_base.analyze_stop_loss(
            spend=spend,
            payout=estimated_payout,
            conversions=conversions
        )
        
        if stop_loss_check["action"] == "STOP IMMEDIATELY":
            return "STOP"
        
        return "CONTINUE"
    
    def _apply_block_5(self, metrics: Dict) -> str:
        """
        Block 5: Aggressive Scaling Logic - ИСПОЛЬЗУЕМ ЛОГИКУ ПОЛЬЗОВАТЕЛЯ
        Правило: ROI > 30% и стабильность = SCALE агрессивно (+30-50%)
        """
        roi = metrics.get("roi", 0)
        profit = metrics.get("profit", 0)
        
        # Считаем что "main path profitable" = прибыль > 0 и ROI > 30%
        is_main_path_profitable = profit > 0 and roi >= 30
        
        # Используем ТВОЙ блок 5
        budget_check = self.scaler.calculate_aggressive_budget_increase(
            current_budget=metrics.get("spend", 0),
            is_main_path_profitable=is_main_path_profitable
        )
        
        if budget_check["action"] == "SCALE IMMEDIATELY":
            return "SCALE"
        
        return "HOLD"
    
    def _calculate_stability(self, campaign_id: str, period_days: int, date_from: str = None, date_to: str = None) -> Dict:
        """
        Рассчитывает стабильность кампании - ИСПОЛЬЗУЕМ БЛОК 7 ПОЛЬЗОВАТЕЛЯ
        """
        roi_history = self._get_roi_history(campaign_id, period_days, date_from, date_to)
        
        # Используем ТВОЙ блок 7 для анализа стабильности
        stability = self.analytics.calculate_stability(roi_history)
        
        return stability
    
    def _find_problems(self, campaign_id: str, period_days: int, date_from: str = None, date_to: str = None) -> str:
        """
        ОПТИМИЗИРОВАННЫЙ: Ищет КЛЮЧЕВЫЕ ИНСАЙТЫ с расчётом impact ($$$)
        - Объединённые SQL запросы (20 → 4)
        - Сортировка по абсолютному impact
        - Топ 2-3 самых критичных
        """
        from datetime import datetime, timedelta
        
        # Определяем период
        if date_from and date_to:
            end_date = date_to
            start_date = date_from
            start_obj = datetime.strptime(start_date, "%Y-%m-%d")
            end_obj = datetime.strptime(end_date, "%Y-%m-%d")
            period_length = (end_obj - start_obj).days + 1
            # Предыдущий период
            prev_end = start_obj - timedelta(days=1)
            prev_start = prev_end - timedelta(days=period_length - 1)
            prev_start_date = prev_start.strftime("%Y-%m-%d")
            prev_end_date = prev_end.strftime("%Y-%m-%d")
        else:
            # Используем последнюю дату из БД
            self.cursor.execute("SELECT MAX(date) FROM traffic_stats")
            max_date_str = self.cursor.fetchone()[0]
            if not max_date_str:
                return []
            
            end_date_obj = datetime.strptime(max_date_str, '%Y-%m-%d').date()
            start_date_obj = end_date_obj - timedelta(days=period_days - 1)
            prev_end_date_obj = start_date_obj - timedelta(days=1)
            prev_start_date_obj = prev_end_date_obj - timedelta(days=period_days - 1)
            
            # Конвертируем в строки для SQL
            end_date = end_date_obj.strftime('%Y-%m-%d')
            start_date = start_date_obj.strftime('%Y-%m-%d')
            prev_end_date = prev_end_date_obj.strftime('%Y-%m-%d')
            prev_start_date = prev_start_date_obj.strftime('%Y-%m-%d')
        
        all_insights = []  # Список ВСЕХ инсайтов с impact
        
        # 1. АНАЛИЗ ВСЕХ ТОКЕНОВ (token2-10) - ОБЪЕДИНЁННЫЙ ЗАПРОС
        # Один UNION запрос вместо 18 отдельных!
        token_columns = ['token2', 'token3', 'token4', 'token5', 'token6', 'token7', 'token8', 'token9', 'token10']
        
        token_unions = []
        for token_col in token_columns:
            token_unions.append(f"""
                SELECT '{token_col}' as field_type,
                       {token_col} as field_value,
                       SUM(clicks) as total_clicks,
                       SUM(CASE WHEN revenue > 0 THEN 1 ELSE 0 END) as conversions,
                       SUM(revenue) as total_revenue,
                       SUM(cost) as total_cost
                FROM traffic_stats
                WHERE campaign_id = ? AND date BETWEEN ? AND ? 
                      AND {token_col} IS NOT NULL AND {token_col} != '' AND {token_col} != 'nan'
                GROUP BY {token_col}
                HAVING total_clicks >= 20
            """)
        
        token_query = " UNION ALL ".join(token_unions)
        
        # Выполняем объединённый запрос (параметры повторяются для каждого UNION)
        params = []
        for _ in token_columns:
            params.extend([campaign_id, start_date, end_date])
        
        self.cursor.execute(token_query, params)
        token_results = self.cursor.fetchall()
        
        # Обрабатываем результаты токенов
        for row in token_results:
            field_type, field_value, clicks, conv, revenue, cost = row
            impact = revenue - cost  # Impact в долларах
            
            if abs(impact) > 5:  # Только значимые (>$5 по модулю)
                type_label = "best" if impact > 0 else "worst"
                value_short = str(field_value)[:12]
                all_insights.append({
                    "type": type_label,
                    "field": field_type,
                    "value": value_short,
                    "clicks": int(clicks),
                    "conv": int(conv),
                    "impact": impact,
                    "text": f"{type_label:5} {field_type} {value_short:12} Clicks {int(clicks)} Conv {int(conv):3} Impact ${impact:+.0f}"
                })
        
        # 2. АНАЛИЗ OS - один запрос
        self.cursor.execute("""
            SELECT os,
                   SUM(clicks) as total_clicks,
                   SUM(CASE WHEN revenue > 0 THEN 1 ELSE 0 END) as conversions,
                   SUM(revenue) as total_revenue,
                   SUM(cost) as total_cost
            FROM traffic_stats
            WHERE campaign_id = ? AND date BETWEEN ? AND ? AND os IS NOT NULL AND os != 'Unknown'
            GROUP BY os
            HAVING total_clicks >= 50
        """, (campaign_id, start_date, end_date))
        
        for row in self.cursor.fetchall():
            os_name, clicks, conv, revenue, cost = row
            impact = revenue - cost
            
            if abs(impact) > 5:
                type_label = "best" if impact > 0 else "worst"
                all_insights.append({
                    "type": type_label,
                    "field": "OS",
                    "value": os_name,
                    "clicks": int(clicks),
                    "conv": int(conv),
                    "impact": impact,
                    "text": f"{type_label:5} OS {os_name:12} Clicks {int(clicks)} Conv {int(conv):3} Impact ${impact:+.0f}"
                })
        
        # 3. АНАЛИЗ DEVICE - один запрос
        self.cursor.execute("""
            SELECT device,
                   SUM(clicks) as total_clicks,
                   SUM(CASE WHEN revenue > 0 THEN 1 ELSE 0 END) as conversions,
                   SUM(revenue) as total_revenue,
                   SUM(cost) as total_cost
            FROM traffic_stats
            WHERE campaign_id = ? AND date BETWEEN ? AND ? AND device IS NOT NULL AND device != 'Unknown'
            GROUP BY device
            HAVING total_clicks >= 50
        """, (campaign_id, start_date, end_date))
        
        for row in self.cursor.fetchall():
            device_name, clicks, conv, revenue, cost = row
            impact = revenue - cost
            
            if abs(impact) > 5:
                type_label = "best" if impact > 0 else "worst"
                all_insights.append({
                    "type": type_label,
                    "field": "Device",
                    "value": device_name,
                    "clicks": int(clicks),
                    "conv": int(conv),
                    "impact": impact,
                    "text": f"{type_label:5} Device {device_name:12} Clicks {int(clicks)} Conv {int(conv):3} Impact ${impact:+.0f}"
                })
        
        # 4. АНАЛИЗ BROWSER - один запрос
        self.cursor.execute("""
            SELECT browser,
                   SUM(clicks) as total_clicks,
                   SUM(CASE WHEN revenue > 0 THEN 1 ELSE 0 END) as conversions,
                   SUM(revenue) as total_revenue,
                   SUM(cost) as total_cost
            FROM traffic_stats
            WHERE campaign_id = ? AND date BETWEEN ? AND ? 
                  AND browser IS NOT NULL AND browser != '' AND browser != 'Unknown'
            GROUP BY browser
            HAVING total_clicks >= 50
        """, (campaign_id, start_date, end_date))
        
        for row in self.cursor.fetchall():
            browser, clicks, conv, revenue, cost = row
            impact = revenue - cost
            browser_short = str(browser)[:15]
            
            if abs(impact) > 5:
                type_label = "best" if impact > 0 else "worst"
                all_insights.append({
                    "type": type_label,
                    "field": "Browser",
                    "value": browser_short,
                    "clicks": int(clicks),
                    "conv": int(conv),
                    "impact": impact,
                    "text": f"{type_label:5} Browser {browser_short:12} Clicks {int(clicks)} Conv {int(conv):3} Impact ${impact:+.0f}"
                })
        
        # 5. СОРТИРОВКА ПО МАКСИМАЛЬНОМУ ВЛИЯНИЮ (abs impact)
        # Показываем 2-3 источника, которые МАКСИМАЛЬНО влияют на результат (best/worst не важно)
        all_insights.sort(key=lambda x: abs(x["impact"]), reverse=True)
        
        # Берём топ 2-3 самых влиятельных
        top_insights = all_insights[:3]
        
        # Возвращаем текст
        if top_insights:
            return "\n".join([insight["text"] for insight in top_insights])
        
        # Fallback: если нет значимых insights, анализируем CR
        if len(all_insights) < 1:
            # Проверяем есть ли данные в предыдущем периоде
            self.cursor.execute("""
                SELECT COUNT(*) FROM traffic_stats
                WHERE campaign_id = ? AND date BETWEEN ? AND ?
            """, (campaign_id, prev_start_date, prev_end_date))
            has_prev_data = self.cursor.fetchone()[0] > 0
            
            if has_prev_data:
                # Есть предыдущий период - сравниваем с ним
                # Текущий CR
                self.cursor.execute("""
                    SELECT SUM(clicks) as clicks,
                           COUNT(CASE WHEN revenue > 0 THEN 1 END) as conversions
                    FROM traffic_stats
                    WHERE campaign_id = ? AND date BETWEEN ? AND ?
                """, (campaign_id, start_date, end_date))
                row = self.cursor.fetchone()
                current_clicks = row[0] if row and row[0] else 0
                current_conv = row[1] if row and row[1] else 0
                current_cr = (current_conv / current_clicks * 100) if current_clicks > 0 else 0
                
                # Предыдущий CR
                self.cursor.execute("""
                    SELECT SUM(clicks) as clicks,
                           COUNT(CASE WHEN revenue > 0 THEN 1 END) as conversions
                    FROM traffic_stats
                    WHERE campaign_id = ? AND date BETWEEN ? AND ?
                """, (campaign_id, prev_start_date, prev_end_date))
                row = self.cursor.fetchone()
                prev_clicks = row[0] if row and row[0] else 0
                prev_conv = row[1] if row and row[1] else 0
                prev_cr = (prev_conv / prev_clicks * 100) if prev_clicks > 0 else 0
                
                # Если CR упал на 20%+
                if prev_cr > 1 and current_cr < prev_cr * 0.8:
                    return f"CR drop from {prev_cr:.1f}% to {current_cr:.1f}%"
        
        # Если совсем нет инсайтов
        return ""
    
    def _get_roi_history(self, campaign_id: str, period_days: int, date_from: str = None, date_to: str = None) -> List[float]:
        """Получает историю ROI по дням"""
        # Если указаны конкретные даты - используем их
        if date_from and date_to:
            start_date = date_from
            end_date = date_to
        else:
            # Иначе используем period_days от последней даты в БД
            self.cursor.execute("SELECT MAX(date) FROM traffic_stats")
            max_date_str = self.cursor.fetchone()[0]
            if not max_date_str:
                return []
            
            end_date = datetime.strptime(max_date_str, '%Y-%m-%d').date()
            start_date = end_date - timedelta(days=period_days - 1)
        
        query = """
            SELECT date, 
                   SUM(revenue) - SUM(cost) as profit,
                   SUM(cost) as spend
            FROM traffic_stats
            WHERE campaign_id = ? AND date BETWEEN ? AND ?
            GROUP BY date
            ORDER BY date
        """
        
        self.cursor.execute(query, (campaign_id, start_date, end_date))
        rows = self.cursor.fetchall()
        
        roi_history = []
        for row in rows:
            profit = row[1] or 0
            spend = row[2] or 0
            roi = ((profit / spend) * 100) if spend > 0 else 0
            roi_history.append(roi)
        
        return roi_history
    
    def _calculate_confidence(self, metrics: Dict, stability: Dict) -> float:
        """
        Рассчитывает confidence (0-100) - ИСПОЛЬЗУЕМ БЛОК 7 ПОЛЬЗОВАТЕЛЯ
        Формула: confidence = (roi_factor × 0.3) + (profit_factor × 0.4) + (stability_factor × 0.3)
        """
        # Используем ТВОЙ блок 7 для расчета confidence
        confidence_result = self.analytics.calculate_confidence(metrics, stability)
        
        # Возвращаем числовое значение (0-100)
        return confidence_result.get("confidence_score", 0)
    
    def _calculate_bot_score(self, metrics: Dict, stability: Dict, confidence: float) -> float:
        """
        Рассчитывает bot_score для ранжирования - ИСПОЛЬЗУЕМ БЛОК 7 ПОЛЬЗОВАТЕЛЯ
        Формула: bot_score = (confidence × 0.4) + (roi_normalized × 0.3) + (stability × 0.3)
        """
        # Используем ТВОЙ блок 7 для расчета bot_score
        bot_score_result = self.analytics.calculate_bot_score(metrics, stability, confidence)
        
        # Возвращаем числовое значение (0-100)
        return bot_score_result.get("bot_score", 0)
    

    def _get_last_scaled_date(self, campaign_id: str) -> Optional[datetime]:
        """Получает дату последнего скейла из Decision Memory"""
        try:
            choices_dir = self.logic_blocks_path / "03_Decision_Memory" / "user_choices"
            if not choices_dir.exists():
                return None
            
            # Ищем последний файл с решением
            for choice_file in sorted(choices_dir.glob("*.json"), reverse=True):
                with open(choice_file) as f:
                    choices = json.load(f)
                    for choice in choices:
                        if choice.get("campaign_id") == campaign_id:
                            if choice.get("your_choice") in ["SCALE", "SCALE_x2", "SCALE_1.6x"]:
                                return datetime.fromisoformat(choice.get("decision_date", "2020-01-01"))
            
            return None
        except:
            return None
