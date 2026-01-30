from typing import Dict, List


class AffiliateAnalyticsEngine:
    """
    БЛОК 7: Аналитика и Метрики.
    Расчет стабильности, волатильности, уверенности (confidence) и итогового рейтинга (bot_score).
    """

    def __init__(self):
        self.weights = {
            "confidence": {
                "roi_weight": 0.3,
                "profit_weight": 0.4,
                "stability_weight": 0.3
            },
            "bot_score": {
                "confidence_weight": 0.4,
                "roi_weight": 0.3,
                "stability_weight": 0.3
            }
        }

    def calculate_stability(self, roi_history: List[float]) -> Dict:
        """
        АНАЛИЗ СТАБИЛЬНОСТИ КАМПАНИИ:
        Определяет тренд, количество стабильных дней и волатильность.
        
        Args:
            roi_history: список ROI по дням [день1, день2, ..., деньN]
        
        Returns:
            {
                "trend": "UPWARD" | "DOWNWARD" | "STABLE",
                "days_stable": количество дней с ROI >= 0,
                "volatility_score": процент дней с отрицательным ROI (0-100)
            }
        """
        if len(roi_history) < 2:
            return {
                "trend": "UNKNOWN",
                "days_stable": 0,
                "volatility_score": 0,
                "reason": "Недостаточно данных для анализа тренда"
            }
        
        # ТРЕНД: сравниваем первый и последний день
        first_roi = roi_history[0]
        last_roi = roi_history[-1]
        
        if last_roi > first_roi:
            trend = "UPWARD"
            trend_description = f"Рост: ROI изменился с {first_roi:.1f}% до {last_roi:.1f}%"
        elif last_roi < first_roi:
            trend = "DOWNWARD"
            trend_description = f"Падение: ROI снизился с {first_roi:.1f}% до {last_roi:.1f}%"
        else:
            trend = "STABLE"
            trend_description = f"Стабилен на уровне {first_roi:.1f}%"
        
        # СТАБИЛЬНЫЕ ДНИ: считаем дни с положительным ROI
        days_stable = sum(1 for roi in roi_history if roi >= 0)
        
        # ВОЛАТИЛЬНОСТЬ: процент минусовых дней
        negative_days = sum(1 for roi in roi_history if roi < 0)
        total_days = len(roi_history)
        volatility_score = (negative_days / total_days) * 100 if total_days > 0 else 0
        
        return {
            "trend": trend,
            "trend_description": trend_description,
            "days_stable": days_stable,
            "days_total": total_days,
            "volatility_score": round(volatility_score, 1),
            "stability_ratio": f"{days_stable}/{total_days} дней в плюсе"
        }

    def calculate_confidence(self, metrics: Dict, stability: Dict) -> Dict:
        """
        РАСЧЕТ УВЕРЕННОСТИ (CONFIDENCE):
        Показывает насколько можно доверять метрикам кампании.
        Формула: confidence = (roi_factor × 0.3) + (profit_factor × 0.4) + (stability_factor × 0.3)
        
        Args:
            metrics: {"roi": float, "profit": float, ...}
            stability: {"volatility_score": float, ...}
        
        Returns:
            {
                "confidence_score": 0-100,
                "confidence_level": "HIGH" | "MEDIUM" | "LOW",
                "breakdown": {...}
            }
        """
        roi = metrics.get("roi", 0)
        profit = metrics.get("profit", 0)
        volatility = stability.get("volatility_score", 0)
        
        # 1. ROI FACTOR (0-100)
        # ROI нормализуем: 100% = score 100, выше 100% тоже cap на 100
        roi_factor = min(100, max(0, roi))
        
        # 2. PROFIT FACTOR (0-100)
        # Положительная прибыль = 50-100, отрицательная = 0-50
        if profit > 0:
            # Логарифмическая шкала: каждые $10 прибыли добавляют очки
            profit_factor = min(100, 50 + (profit / 10))
        else:
            # Убыток снижает фактор (каждые -$10 убытка = -1 очко)
            profit_factor = max(0, 50 + (profit / 10))
        
        # 3. STABILITY FACTOR (0-100)
        # Обратное значение волатильности: меньше волатильность = больше стабильность
        stability_factor = 100 - volatility
        
        # ИТОГОВЫЙ РАСЧЕТ
        confidence = (
            roi_factor * self.weights["confidence"]["roi_weight"] +
            profit_factor * self.weights["confidence"]["profit_weight"] +
            stability_factor * self.weights["confidence"]["stability_weight"]
        )
        
        confidence_score = max(0, min(100, confidence))
        
        # Определяем уровень уверенности
        if confidence_score >= 80:
            level = "HIGH"
            interpretation = "Высокая уверенность - данные надежны"
        elif confidence_score >= 50:
            level = "MEDIUM"
            interpretation = "Средняя уверенность - нужно больше данных"
        else:
            level = "LOW"
            interpretation = "Низкая уверенность - высокие риски"
        
        return {
            "confidence_score": round(confidence_score, 1),
            "confidence_level": level,
            "interpretation": interpretation,
            "breakdown": {
                "roi_factor": round(roi_factor, 1),
                "profit_factor": round(profit_factor, 1),
                "stability_factor": round(stability_factor, 1)
            }
        }

    def calculate_bot_score(self, metrics: Dict, stability: Dict, confidence: float) -> Dict:
        """
        РАСЧЕТ BOT SCORE (Итоговый рейтинг):
        Используется для ранжирования кампаний в TOP-5.
        Формула: bot_score = (confidence × 0.4) + (roi × 0.3) + (stability × 0.3)
        
        Args:
            metrics: {"roi": float, ...}
            stability: {"volatility_score": float, ...}
            confidence: 0-100
        
        Returns:
            {
                "bot_score": 0-100,
                "rating": "EXCELLENT" | "GOOD" | "AVERAGE" | "POOR",
                "breakdown": {...}
            }
        """
        roi = metrics.get("roi", 0)
        volatility = stability.get("volatility_score", 0)
        
        # 1. ROI нормализуем (0-100)
        roi_normalized = min(100, max(0, roi))
        
        # 2. Stability score (0-100): обратное значение волатильности
        stability_score = 100 - volatility
        
        # 3. Итоговая формула
        bot_score = (
            confidence * self.weights["bot_score"]["confidence_weight"] +
            roi_normalized * self.weights["bot_score"]["roi_weight"] +
            stability_score * self.weights["bot_score"]["stability_weight"]
        )
        
        bot_score_value = min(100, max(0, bot_score))
        
        # Определяем рейтинг
        if bot_score_value >= 80:
            rating = "EXCELLENT"
            description = "Отличная кампания для масштабирования"
        elif bot_score_value >= 60:
            rating = "GOOD"
            description = "Хорошая кампания, можно продолжать"
        elif bot_score_value >= 40:
            rating = "AVERAGE"
            description = "Средние показатели, требует оптимизации"
        else:
            rating = "POOR"
            description = "Слабая кампания, рассмотреть остановку"
        
        return {
            "bot_score": round(bot_score_value, 1),
            "rating": rating,
            "description": description,
            "breakdown": {
                "confidence_contribution": round(confidence * 0.4, 1),
                "roi_contribution": round(roi_normalized * 0.3, 1),
                "stability_contribution": round(stability_score * 0.3, 1)
            }
        }

    def analyze_trend_details(self, roi_history: List[float]) -> Dict:
        """
        ДЕТАЛЬНЫЙ АНАЛИЗ ТРЕНДА:
        Смотрим не только на первый/последний день, но на всю динамику.
        """
        if len(roi_history) < 3:
            return {"status": "Недостаточно данных для детального анализа"}
        
        # Средний ROI
        avg_roi = sum(roi_history) / len(roi_history)
        
        # Последние 3 дня vs предыдущие
        # Если дней ровно 3 - сравниваем с собой, иначе с предыдущими
        recent_count = min(3, len(roi_history))
        recent_avg = sum(roi_history[-recent_count:]) / recent_count
        
        if len(roi_history) > 3:
            previous_avg = sum(roi_history[:-3]) / len(roi_history[:-3])
        else:
            # Если дней ровно 3 или меньше - используем средний как базу
            previous_avg = avg_roi
        
        # Определяем реальный тренд
        if recent_avg > previous_avg * 1.1:  # +10%
            real_trend = "STRONG_UPWARD"
            trend_message = f"Сильный рост: последние дни {recent_avg:.1f}% vs ранее {previous_avg:.1f}%"
        elif recent_avg > previous_avg:
            real_trend = "WEAK_UPWARD"
            trend_message = f"Слабый рост: {recent_avg:.1f}% vs {previous_avg:.1f}%"
        elif recent_avg < previous_avg * 0.9:  # -10%
            real_trend = "STRONG_DOWNWARD"
            trend_message = f"Сильное падение: {recent_avg:.1f}% vs {previous_avg:.1f}%"
        elif recent_avg < previous_avg:
            real_trend = "WEAK_DOWNWARD"
            trend_message = f"Слабое падение: {recent_avg:.1f}% vs {previous_avg:.1f}%"
        else:
            real_trend = "STABLE"
            trend_message = f"Стабилен на уровне {avg_roi:.1f}%"
        
        # Максимум и минимум
        max_roi = max(roi_history)
        min_roi = min(roi_history)
        roi_range = max_roi - min_roi
        
        return {
            "real_trend": real_trend,
            "trend_message": trend_message,
            "avg_roi": round(avg_roi, 1),
            "recent_avg": round(recent_avg, 1),
            "previous_avg": round(previous_avg, 1),
            "max_roi": round(max_roi, 1),
            "min_roi": round(min_roi, 1),
            "roi_range": round(roi_range, 1),
            "volatility_comment": "Высокая волатильность" if roi_range > 50 else "Умеренная волатильность"
        }

    def get_scaling_recommendation(self, metrics: Dict, stability: Dict, confidence: float) -> Dict:
        """
        РЕКОМЕНДАЦИЯ ПО МАСШТАБИРОВАНИЮ:
        Объединяет все метрики для финального решения.
        """
        roi = metrics.get("roi", 0)
        profit = metrics.get("profit", 0)
        trend = stability.get("trend", "UNKNOWN")
        volatility = stability.get("volatility_score", 0)
        
        # Критерии для SCALE
        if roi >= 100 and profit > 20 and volatility < 20 and trend == "UPWARD":
            return {
                "verdict": "SCALE",
                "confidence": confidence,
                "reasoning": f"Отличные показатели: ROI {roi:.0f}%, профит ${profit:.0f}, стабилен, растет"
            }
        
        # Критерии для OPTIMIZE
        elif roi >= 50 and roi < 100:
            return {
                "verdict": "OPTIMIZE",
                "confidence": confidence,
                "reasoning": f"Хороший ROI {roi:.0f}%, но есть потенциал для роста"
            }
        
        # Критерии для HOLD
        elif roi >= 20 and roi < 50:
            return {
                "verdict": "HOLD",
                "confidence": confidence,
                "reasoning": f"ROI {roi:.0f}% средний, наблюдаем за динамикой"
            }
        
        # Критерии для TEST
        elif roi >= 0 and roi < 20:
            return {
                "verdict": "TEST",
                "confidence": confidence,
                "reasoning": f"ROI {roi:.0f}% низкий, требуется больше данных"
            }
        
        # STOP
        else:
            return {
                "verdict": "STOP",
                "confidence": confidence,
                "reasoning": f"ROI {roi:.0f}% отрицательный, рассмотреть остановку"
            }
