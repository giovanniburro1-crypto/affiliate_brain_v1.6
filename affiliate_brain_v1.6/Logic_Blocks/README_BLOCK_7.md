# 📊 БЛОК 7: Аналитика и Метрики

## Описание

Блок 7 содержит полезные математические знания из `BotAgent` для анализа кампаний:
- Расчет стабильности и тренда
- Определение волатильности
- Расчет уверенности (confidence)
- Итоговый рейтинг (bot_score)

## Основные методы

### 1. `calculate_stability(roi_history)`

Анализирует стабильность кампании по истории ROI.

**Входные данные:**
```python
roi_history = [150, 160, 155, 140, 165, 145, 170]  # ROI по дням
```

**Выход:**
```python
{
    "trend": "UPWARD" | "DOWNWARD" | "STABLE",
    "trend_description": "Рост: ROI изменился с 150.0% до 170.0%",
    "days_stable": 7,  # дней с ROI >= 0
    "days_total": 7,
    "volatility_score": 0.0,  # процент минусовых дней
    "stability_ratio": "7/7 дней в плюсе"
}
```

### 2. `calculate_confidence(metrics, stability)`

Рассчитывает уверенность в метриках (насколько можно доверять данным).

**Формула:**
```
confidence = (roi_factor × 0.3) + (profit_factor × 0.4) + (stability_factor × 0.3)
```

**Входные данные:**
```python
metrics = {
    "roi": 160,
    "profit": 36.89,
    "cost": 23.11
}
stability = {
    "volatility_score": 0.0
}
```

**Выход:**
```python
{
    "confidence_score": 81.5,  # 0-100
    "confidence_level": "HIGH" | "MEDIUM" | "LOW",
    "interpretation": "Высокая уверенность - данные надежны",
    "breakdown": {
        "roi_factor": 100,
        "profit_factor": 53.7,
        "stability_factor": 100.0
    }
}
```

### 3. `calculate_bot_score(metrics, stability, confidence)`

Итоговый рейтинг для ранжирования кампаний в TOP-5.

**Формула:**
```
bot_score = (confidence × 0.4) + (roi × 0.3) + (stability × 0.3)
```

**Выход:**
```python
{
    "bot_score": 92.6,  # 0-100
    "rating": "EXCELLENT" | "GOOD" | "AVERAGE" | "POOR",
    "description": "Отличная кампания для масштабирования",
    "breakdown": {
        "confidence_contribution": 32.6,
        "roi_contribution": 30.0,
        "stability_contribution": 30.0
    }
}
```

### 4. `analyze_trend_details(roi_history)`

Детальный анализ тренда (не только первый/последний день).

**Выход:**
```python
{
    "real_trend": "STRONG_UPWARD" | "WEAK_UPWARD" | "STABLE" | "WEAK_DOWNWARD" | "STRONG_DOWNWARD",
    "trend_message": "Слабый рост: 160.0% vs 151.2%",
    "avg_roi": 155.0,
    "recent_avg": 160.0,  # последние 3 дня
    "previous_avg": 151.2,
    "max_roi": 170,
    "min_roi": 140,
    "roi_range": 30,
    "volatility_comment": "Умеренная волатильность"
}
```

### 5. `get_scaling_recommendation(metrics, stability, confidence)`

Финальная рекомендация по масштабированию.

**Выход:**
```python
{
    "verdict": "SCALE" | "OPTIMIZE" | "HOLD" | "TEST" | "STOP",
    "confidence": 81.5,
    "reasoning": "Отличные показатели: ROI 160%, профит $37, стабилен, растет"
}
```

## Примеры использования

### Пример 1: Растущая кампания

```python
from Logic_Blocks.block_7_analytics import AffiliateAnalyticsEngine

engine = AffiliateAnalyticsEngine()

roi_history = [150, 160, 155, 140, 165, 145, 170]
metrics = {"roi": 160, "profit": 36.89, "cost": 23.11}

stability = engine.calculate_stability(roi_history)
confidence = engine.calculate_confidence(metrics, stability)
bot_score = engine.calculate_bot_score(metrics, stability, confidence['confidence_score'])

print(f"Trend: {stability['trend']}")
print(f"Confidence: {confidence['confidence_score']}%")
print(f"Bot Score: {bot_score['bot_score']}%")
```

### Пример 2: Падающая кампания

```python
roi_history = [200, 190, 180, 160, 150, 130, 120]  # Падение!
metrics = {"roi": 160, "profit": 36.89, "cost": 23.11}

stability = engine.calculate_stability(roi_history)
# Trend: DOWNWARD
# Volatility: 0% (все дни в плюсе, но падает)

trend_details = engine.analyze_trend_details(roi_history)
# Real Trend: STRONG_DOWNWARD (последние 3 дня хуже предыдущих)
```

## Отличие от старой логики BotAgent

### ❌ СТАРАЯ ЛОГИКА (в bot_agent.py):

```python
# Жесткие шаблоны
if trend == "DOWNWARD":
    return f"ROI {roi:.0f}% но падает, ждём стабилизации - {confidence:.0f}%"
```

**Проблема:** Для ROI 160% с падением выдает "ждём стабилизации" - неправильно!

### ✅ НОВАЯ ЛОГИКА (в block_7_analytics.py):

```python
# Умный анализ
trend_details = analyze_trend_details(roi_history)
if trend_details['real_trend'] == "STRONG_DOWNWARD" and roi >= 100:
    reasoning = f"ROI {roi}% отличный, НО сильно падает. Нужна срочная оптимизация!"
```

**Преимущество:** Различает типы падения и дает правильные рекомендации.

## Как интегрировать в BotAgent

Вместо жестких формул в `BotAgent._generate_reasoning()` использовать методы блока 7:

```python
# В bot_agent.py
from Logic_Blocks.block_7_analytics import AffiliateAnalyticsEngine

analytics = AffiliateAnalyticsEngine()

# Вместо шаблонов
trend_details = analytics.analyze_trend_details(roi_history)
reasoning = analytics.get_scaling_recommendation(metrics, stability, confidence)['reasoning']
```

## Тестирование

Запустить тесты:

```bash
python test_block_7.py
python test_block_7_downward.py
```
