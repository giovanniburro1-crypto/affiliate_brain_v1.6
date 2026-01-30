# 🧠 LOGIC BLOCKS - Моя логика принятия решений

## Описание

Эта папка содержит **ТВОЮ** логику принятия решений в арбитраже, закодированную в Python.

Каждый блок представляет определенный аспект твоего опыта и правил работы с кампаниями.

---

## 📚 Структура блоков

### **БЛОК 1: Основа стратегии** (`block_1_base.py`)
**Класс:** `AffiliateKnowledgeBase`

**Что умеет:**
- **Stop Loss**: Правило стопа (2 выплаты без лидов = STOP)
- **Поиск "Зацепа"**: Критерий успеха (3+ конверсии)
- **Whitelist Scaling**: Стратегия повышения ставки при сужении таргета

**Пример:**
```python
kb = AffiliateKnowledgeBase()
stop = kb.analyze_stop_loss(spend=20, payout=10, conversions=0)
# STOP IMMEDIATE если spend >= 2 × payout
```

---

### **БЛОК 2: Оптимизация** (`block_2_optimize.py`)
**Класс:** `AffiliateOptimizationEngine`

**Что умеет:**
- **Распределение трафика**: Веса → проценты (100/50/100 → 40%/20%/40%)
- **Стратегия ставок**: Осторожность в первые 2 дня, агрессия потом
- **Бюджет тестов**: $20-30/день, НИКОГДА не Total Budget

**Пример:**
```python
engine = AffiliateOptimizationEngine()
shares = engine.calculate_traffic_share([100, 50, 100])
# → 40%, 20%, 40%
```

---

### **БЛОК 3: Кризис и Blacklist** (`block_3_crisis.py`)
**Класс:** `AffiliateBlacklistEngine`

**Что умеет:**
- **Blacklist**: Источник с 50+ кликов и ROI < -50% → БАН
- **Direct Link Test**: Тест без лендинга (проверка оффера)
- **Multi-Offer**: Держим 2-3 запасных оффера при волатильности

**Пример:**
```python
engine = AffiliateBlacklistEngine()
blacklist = engine.analyze_source_for_blacklist(clicks=60, roi=-60, spend=30)
# → EXCLUDE (Blacklist)
```

---

### **БЛОК 4: Волатильность** (`block_4_volatility.py`)
**Класс:** `AffiliateVolatilityPhase4`

**Что умеет:**
- **Анализ волатильности**: Защита бюджета при скачках ROI
- **EPC/CPC Deviation**: Правило отклонения ставки от EPC
- **Concentration Rule**: Диверсификация офферов (не все яйца в одной корзине)

**Пример:**
```python
engine = AffiliateVolatilityPhase4()
analysis = engine.analyze_volatility_and_budget(
    daily_roi_history=[20, -10, 30, 5],
    current_budget=50
)
```

---

### **БЛОК 5: Агрессивное масштабирование** (`block_5_scale.py`)
**Класс:** `AffiliateExperimentsPhase5`

**Что умеет:**
- **Агрессивный бюджет**: +30-50% сегодня же (если основной путь в плюсе)
- **Изоляция лидера**: Оставляем в старом пути (Path Karma), переносим только если свой Jump
- **Аутсайдеры**: Минусовые ≤30%, плюсовые ≤50%
- **Lander Test**: x1 выплата без лидов = STOP

**Пример:**
```python
engine = AffiliateExperimentsPhase5()
budget = engine.calculate_aggressive_budget_increase(
    current_budget=100,
    is_main_path_profitable=True
)
# → Поднять до $130-150
```

**Ключевые правила:**
- ❌ Нельзя скейлить убыток
- ✅ Winner перекроет риск тестов
- 🛑 x1 выплата без лидов = мертвый ленд

---

### **БЛОК 6: Логика выплат** (`block_6_payouts.py`)
**Класс:** `AffiliatePayoutEnginePhase6`

**Что умеет:**
- **Blacklist по Payout**: Разные правила для разных выплат
- **Scaling Budget**: Округление бюджета (x2, x4, x8 вместо +37%)
- **Zacep Protection**: Защита прибыльного пути
- **Test Limit**: Лимиты тестов по размеру выплаты

**Пример:**
```python
engine = AffiliatePayoutEnginePhase6()
scaling = engine.calculate_budget_scaling_rounded(current_budget=73)
# → $80 (округляем до красивого числа)
```

---

### **БЛОК 7: Аналитика и Метрики** (`block_7_analytics.py`) 🆕
**Класс:** `AffiliateAnalyticsEngine`

**Что умеет:**
- **Стабильность**: Расчет тренда (UPWARD/DOWNWARD/STABLE), волатильности
- **Confidence**: Уверенность в данных (0-100%)
- **Bot Score**: Итоговый рейтинг для TOP-5
- **Детальный анализ тренда**: Не только первый/последний день
- **Рекомендации**: Умные советы по масштабированию

**Формулы:**
```
confidence = (roi × 0.3) + (profit × 0.4) + (stability × 0.3)
bot_score = (confidence × 0.4) + (roi × 0.3) + (stability × 0.3)
```

**Пример:**
```python
engine = AffiliateAnalyticsEngine()
stability = engine.calculate_stability([150, 160, 155, 170])
confidence = engine.calculate_confidence(metrics, stability)
bot_score = engine.calculate_bot_score(metrics, stability, confidence['confidence_score'])
```

**См. детали:** [README_BLOCK_7.md](./README_BLOCK_7.md)

---

## 🔗 Интеграция блоков

### Использование в `BotAgent`:

```python
from Logic_Blocks.block_1_base import AffiliateKnowledgeBase
from Logic_Blocks.block_5_scale import AffiliateExperimentsPhase5
from Logic_Blocks.block_7_analytics import AffiliateAnalyticsEngine

# БЛОК 1: Проверяем Stop Loss
kb = AffiliateKnowledgeBase()
stop_check = kb.analyze_stop_loss(spend, payout, conversions)

# БЛОК 5: Проверяем критерии скейлинга
scaler = AffiliateExperimentsPhase5()
lander_test = scaler.evaluate_lander_test_rules(spend, payout, conversions, roi)

# БЛОК 7: Аналитика
analytics = AffiliateAnalyticsEngine()
stability = analytics.calculate_stability(roi_history)
confidence = analytics.calculate_confidence(metrics, stability)
```

### Использование в `LogicBlocksManager`:

```python
from components.logic_blocks_manager import LogicBlocksManager

manager = LogicBlocksManager('Logic_Blocks/')
results = manager.run_all(campaign_data)
```

---

## 📊 Ключевые концепции

### 1. **"Зацеп" (Hook)**
Главная цель тестов - найти источник/оффер с **3+ конверсиями**.

### 2. **Path Karma**
Накопленная оптимизация пути. Не переносим лидера без причины.

### 3. **Stop Loss**
**2 выплаты без лидов = STOP**. Не держим убытки дольше.

### 4. **Агрессивный скейлинг**
+30-50% бюджета **сегодня же**, если основной путь в плюсе.

### 5. **Whitelist Strategy**
Сужаем таргет → повышаем ставку (+20%), чтобы выкупить 100% качественного трафика.

### 6. **Jump (Домонетизация)**
Позволяет ставить в ноль по EPC (заработок с Push/AddMon).

### 7. **Волатильность**
Процент дней с отрицательным ROI. Чем ниже - тем стабильнее.

---

## 🧪 Тестирование блоков

Запустить тесты:

```bash
# Тест блока 7
python test_block_7.py
python test_block_7_downward.py

# Тест всех блоков (через manager)
python -c "from components.logic_blocks_manager import LogicBlocksManager; m = LogicBlocksManager('Logic_Blocks/'); print(m.get_blocks_info())"
```

---

## 📝 Следующие шаги

1. **Интегрировать блоки в `BotAgent`**
   - Заменить жесткие шаблоны на вызовы блоков
   - `_generate_reasoning()` → использовать логику из блоков

2. **Добавить больше правил из твоего опыта**
   - Конкретные примеры "зацепов"
   - Правила по OS/Device
   - Правила по времени суток

3. **Использовать в AI Council**
   - AI роли должны знать о твоих правилах
   - "BOT PRO" может ссылаться на блок 5
   - "RISK MANAGER" может использовать блок 3

---

## 🎯 Философия блоков

**Цель:** Научить бота думать как ты.

- ✅ Конкретные правила (не абстракции)
- ✅ Основано на реальном опыте
- ✅ Объяснения "почему" (не только "что")
- ✅ Модульность (каждый блок = отдельная область)

**Не AI, а твоя логика в коде.**
