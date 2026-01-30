# Affiliate Brain v1.5 — ПОЛНАЯ ROADMAP РАЗРАБОТКИ

## 📌 СТАТУС: In Development (Phase 2 — Integration & Enhancement)

---

# 1. OVERVIEW & ARCHITECTURE

## 1.1 Общее описание
**Affiliate Brain** — это автоматизированная ETL-система для анализа трафика и генерации контента через AI.

**Основная идея:**
- Система загружает CSV отчёты из трекера (Binom)
- Парсит данные в БД (traffic_stats, additional_monetization, orphans)
- Матчит "orphans" (доп монетизация без parent) с "parents" (основной трафик)
- Рассчитывает Real ROI (затраты + доходы)
- AI Council анализирует данные и выдаёт рекомендации
- Пользователь видит всё на красивом HTML дашборде

## 1.2 Архитектура "Пирамида"

```
┌─────────────────────────────────────────────────┐
│   ВЕРХНИЙ УРОВЕНЬ (AI Council)                  │
│   - 8 агентов (CEO, Optimist, Skeptic и др.)   │
│   - Анализ данных                               │
│   - Рекомендации по стоп-листам                 │
└─────────────────────────────────────────────────┘
                        ↑
┌─────────────────────────────────────────────────┐
│   СРЕДНИЙ УРОВЕНЬ (SQL Core)                    │
│   - traffic_stats (основной трафик, cost+rev)   │
│   - additional_monetization (доп монетизация)   │
│   - orphans (неmatshed дополнительная)          │
│   - match_orphans() функция                     │
└─────────────────────────────────────────────────┘
                        ↑
┌─────────────────────────────────────────────────┐
│   НИЖНИЙ УРОВЕНЬ (Data Ingestion)               │
│   - file_processor.py (парсит CSV)              │
│   - monetization_loader.py (загружает доп)      │
│   - sales_loader.py (загружает sales)           │
│   - Определение типов файлов                    │
└─────────────────────────────────────────────────┘
```

## 1.3 Типы файлов

### **MAIN файлы** (основной трафик)
- Содержат: Date, Campaign_ID, Token1, Cost, Revenue, Click_ID, ...26 колонок
- Где: `/Input_Reports/`
- Имя: `Traffichunt_14-26.xlsx` (пример)
- Обработка: → `traffic_stats` таблица
- Проверка: `if "Monetisation" NOT in row["Traffic Source"]`

### **PUSH/DL файлы** (дополнительная монетизация)
- Содержат: Date, Token1, Revenue (NO Cost)
- Где: `/Input_Reports/`
- Имя: `январь_доп_1-13.xlsx` (пример)
- Обработка: → `additional_monetization` (если матчится) или `orphans` (если нет)
- Проверка: `if "Monetisation" in row["Traffic Source"]`

### **SALES файлы** (продажи)
- Формат: `Date;Token1;Type;Quantity;Revenue` (разделитель `;`)
- Где: `/Input_Reports/`
- Имя: содержит "sele" в имени (например, `sales_1-13.xlsx`)
- Обработка: → `additional_monetization` или `orphans`
- Проверка: `if "sele" in filename.lower()`

---

# 2. CURRENT STATE (Что уже есть)

## 2.1 Рабочие компоненты
✅ **main.py** (74KB FastAPI)
- Все endpoints реализованы
- `match_orphans_with_parents()` функция существует
- CORS настроен
- БД работает

✅ **dashboard.html** (красивый интерфейс)
- Метрики
- Таблицы
- Модальные окна
- JavaScript логика

✅ **components/**
- `database_engine.py` — работа с БД
- `file_processor.py` — парсинг файлов
- `monetization_loader.py` — загрузка монетизации
- `sales_loader.py` — загрузка sales

✅ **Logic_Blocks/** — модули знаний для AI
- block_1_base.py до block_7_analytics.py

## 2.2 Что НЕ работает / нужно доделать
❌ Endpoint `/api/match-orphans` — **НЕТ** (нужен для кнопки)
❌ Кнопка "🔗 Проверить parents" в dashboard — **НЕТ**
❌ Логирование матчинга — **НЕПОЛНОЕ**
❌ Статистика по orphans — **НЕПОЛНАЯ**
❌ Integration Logic_Blocks → AI Council — **В РАЗРАБОТКЕ**

---

# 3. REQUIREMENTS & LOGIC

## 3.1 Логика загрузки файлов

### **Шаг 1: Определение типа файла**
```python
# По названию файла
if "sele" in filename.lower():
    file_type = "SALES"
else:
    # По содержимому (Traffic Source колонка)
    if "Monetisation" in row["Traffic Source"]:
        file_type = "PUSH/DL"  # additional_monetization
    else:
        file_type = "MAIN"  # traffic_stats
```

### **Шаг 2: Парсинг CSV**
```python
# Очистить пустые Token1
if pd.isna(row["Token 1"]) or row["Token 1"] == "":
    skip_row()

# Извлечь числовой префикс из Token1
token1_prefix = str(row["Token 1"]).split('_')[0]  # "12345" из "12345_PARENT"
```

### **Шаг 3: Загрузка в БД**
- MAIN → `traffic_stats`
- PUSH/DL → сразу попытаемся матчить с traffic_stats
- SALES → сразу попытаемся матчить с traffic_stats

### **Шаг 4: Матчинг orphans**
```python
# Ищем parent в traffic_stats
SELECT * FROM traffic_stats 
WHERE token1 = token1_prefix 
AND date = orphan_date

# Если найден:
- Суммируем revenue: parent.revenue + orphan.revenue
- Переносим запись в additional_monetization
- Удаляем из orphans

# Если НЕ найден:
- Оставляем в orphans (на будущее)
```

## 3.2 Структура таблиц БД

### **traffic_stats** (основной трафик)
```sql
CREATE TABLE traffic_stats (
    id INTEGER PRIMARY KEY,
    date TEXT,
    campaign_id TEXT,
    token1 TEXT,              -- ТОЛЬКО ЦИФРЫ (например, "1000")
    cost REAL,
    revenue REAL,
    click_id TEXT UNIQUE,
    traffic_source TEXT,
    device_type TEXT,
    country TEXT,
    -- ... остальные 26 колонок
);
```

### **additional_monetization** (успешно матчинные)
```sql
CREATE TABLE additional_monetization (
    id INTEGER PRIMARY KEY,
    date TEXT,
    campaign_id TEXT,
    token1 TEXT,              -- с суффиксом (например, "1000_t_zp")
    revenue REAL,
    click_id TEXT,
    source TEXT,              -- 'push', 'dl', 'sales'
);
```

### **orphans** (не матчинные)
```sql
CREATE TABLE orphans (
    id INTEGER PRIMARY KEY,
    date TEXT,
    campaign_id TEXT,
    token1 TEXT,              -- с суффиксом
    revenue REAL,
    click_id TEXT,
    source TEXT,
    created_at TIMESTAMP,
);
```

## 3.3 Real ROI Calculation

Для каждой компании (по token1):
```
Total_Revenue = traffic_stats.revenue + additional_monetization.revenue
Total_Cost = traffic_stats.cost
Real_ROI = (Total_Revenue - Total_Cost) / Total_Cost * 100%
```

---

# 4. DEVELOPMENT ROADMAP — ЭТАПЫ РАЗРАБОТКИ

## ЭТАП 1: Endpoint `/api/match-orphans` (30 мин)

### Что делать:
1. **Открыть:** `main.py`
2. **Найти:** функцию `match_orphans_with_parents()`
3. **Убедиться:** что она возвращает `(matched_count, remaining_orphans)`
4. **Добавить** новый endpoint:

```python
@app.post("/api/match-orphans")
async def match_orphans_endpoint(request: Request):
    """
    Вручную запустить матчинг orphans с parents.
    Возвращает статистику матчинга.
    """
    try:
        matched_count, remaining_orphans = match_orphans_with_parents()
        
        return {
            "status": "success",
            "message": f"Матчинг завершен",
            "matched_count": matched_count,
            "remaining_orphans": remaining_orphans,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Ошибка при матчинге: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }
```

### Проверка:
- ✅ Endpoint доступен: `POST /api/match-orphans`
- ✅ Возвращает JSON: `{status, message, matched_count, remaining_orphans, timestamp}`
- ✅ Нет ошибок в консоли FastAPI

---

## ЭТАП 2: Кнопка "🔗 Проверить parents" в dashboard (30 мин)

### Что делать:
1. **Открыть:** `components/dashboard.html`
2. **Найти:** элемент с кнопкой `📤 Upload Data`
3. **Добавить после неё** кнопку:

```html
<button onclick="matchOrphans()" class="btn btn-success" style="margin-left: 10px;">
    🔗 Проверить parents
</button>
```

4. **Добавить в `<script>` раздел** функцию `matchOrphans()`:

```javascript
async function matchOrphans() {
    try {
        // Показать загрузку
        document.getElementById('matchOrphansResult').innerHTML = 
            '<p style="text-align: center; color: #666;">⏳ Проверяю parents...</p>';
        document.getElementById('matchOrphansModal').style.display = 'block';
        
        // Запрос к backend
        const response = await fetch('/api/match-orphans', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            document.getElementById('matchOrphansResult').innerHTML = `
                <div style="background-color: #f0fdf4; padding: 20px; border-radius: 8px; border-left: 4px solid #22c55e;">
                    <h3 style="color: #22c55e; margin-top: 0;">✅ Матчинг завершен!</h3>
                    <p><strong>Матчинговано:</strong> <span style="font-size: 24px; color: #22c55e;">${data.matched_count}</span></p>
                    <p><strong>Осталось orphans:</strong> <span style="font-size: 24px; color: #f97316;">${data.remaining_orphans}</span></p>
                </div>
            `;
        } else {
            document.getElementById('matchOrphansResult').innerHTML = `
                <div style="background-color: #fef2f2; padding: 20px; border-radius: 8px; border-left: 4px solid #ef4444;">
                    <h3 style="color: #ef4444;">❌ Ошибка</h3>
                    <p>${data.message}</p>
                </div>
            `;
        }
    } catch (error) {
        document.getElementById('matchOrphansResult').innerHTML = `
            <div style="background-color: #fef2f2; padding: 20px; border-radius: 8px; border-left: 4px solid #ef4444;">
                <h3 style="color: #ef4444;">❌ Ошибка сети</h3>
                <p>${error.message}</p>
            </div>
        `;
    }
}
```

5. **Добавить модальное окно** (если его нет):

```html
<div id="matchOrphansModal" class="modal" style="display:none;">
    <div class="modal-content">
        <span class="close" onclick="document.getElementById('matchOrphansModal').style.display='none';">&times;</span>
        <h2>🔗 Результаты матчинга</h2>
        <div id="matchOrphansResult"></div>
        <button onclick="document.getElementById('matchOrphansModal').style.display='none';" class="btn btn-primary">Закрыть</button>
    </div>
</div>
```

### Проверка:
- ✅ Кнопка видна рядом с Upload Data
- ✅ При клике открывается модальное окно
- ✅ Показывает "⏳ Проверяю parents..."
- ✅ После ответа от сервера показывает результаты (матчинновано + осталось orphans)
- ✅ Нет ошибок в browser console (F12)

---

## ЭТАП 3: Тестирование на реальных данных (30 мин)

### Что делать:
1. **Подготовить данные:**
   - Поместить `Traffichunt_14-26.xlsx` в `/Input_Reports/`
   - Поместить `январь_доп_1-13.xlsx` в `/Input_Reports/`

2. **Запустить приложение:**
   ```bash
   cd /Users/andreylp/Desktop/affiliate_brain_v1.5
   python main.py
   ```

3. **Открыть браузер:** `http://localhost:8000`

4. **Тестовый сценарий:**
   - Нажать кнопку `📤 Upload Data`
   - Загрузить `Traffichunt_14-26.xlsx`
   - Жать кнопку `🔗 Проверить parents`
   - Ожидать результаты (должно показать матчинновано + осталось orphans)
   - Загрузить `январь_доп_1-13.xlsx`
   - Снова нажать `🔗 Проверить parents`
   - Проверить, что количество orphans уменьшилось

5. **Проверить логи:**
   - Консоль FastAPI должна показать успешное выполнение
   - БД должна содержать обновленные данные

### Проверка:
- ✅ Файлы загружаются без ошибок
- ✅ Матчинг работает
- ✅ Количество orphans уменьшается после загрузки файлов
- ✅ Дашборд обновляется и показывает корректные метрики

---

## ЭТАП 4: Улучшение логирования (1 час)

### Что делать:
1. **Добавить логирование в `match_orphans_with_parents()`:**
   ```python
   import logging
   logger = logging.getLogger(__name__)
   
   def match_orphans_with_parents():
       logger.info(f"Начало матчинга orphans...")
       matched_count = 0
       
       # Логика матчинга...
       
       logger.info(f"Матчинговано: {matched_count} записей")
       return matched_count, remaining_orphans
   ```

2. **Добавить статистику в endpoint `/api/match-orphans`:**
   ```python
   {
       "status": "success",
       "matched_count": 100,
       "remaining_orphans": 10,
       "match_rate": 90.9,  # percentage
       "timestamp": "2026-01-29T14:50:00"
   }
   ```

### Проверка:
- ✅ Логи содержат полную информацию о матчинге
- ✅ Endpoint возвращает процент успешного матчинга

---

## ЭТАП 5: Интеграция Logic_Blocks (постепенно)

### Что делать:
1. Анализировать `Logic_Blocks/block_*.py`
2. Подключать к AI Council по одному блоку
3. Тестировать интеграцию

**Примечание:** Этот этап будет уточняться по ходу разработки.

---

# 5. FILE STRUCTURE & COMPONENTS

```
affiliate_brain_v1.5/
├── main.py                          (FastAPI backend, 74KB)
├── Affiliate_Data_Core.db           (SQLite БД)
├── PRD.md                           (этот файл)
├── README.md
├── SECURITY.md
├── CHANGES_LOG.md
│
├── components/
│   ├── __init__.py
│   ├── dashboard.html               (✅ основной интерфейс)
│   ├── upload.html                  (✅ загрузка файлов)
│   ├── config_prompts.html          (конфиги AI)
│   ├── login_config.html            (авторизация)
│   ├── bot_analysis.html            (анализ бота)
│   │
│   ├── database_engine.py           (✅ работа с БД)
│   ├── file_processor.py            (✅ парсинг MAIN файлов)
│   ├── monetization_loader.py       (✅ парсинг PUSH/DL)
│   ├── sales_loader.py              (✅ парсинг SALES)
│   ├── data_loader.py               (загрузчик данных)
│   ├── templates_stats.py           (статистика по шаблонам)
│   ├── analysis_by_sources.py       (анализ по источникам)
│   │
│   ├── ai_council.py                (AI Council основной модуль)
│   ├── ai_council_v2.py             (AI Council v2)
│   ├── bot_engine.py                (логика бота)
│   ├── bot_top5.py                  (TOP-5 анализ)
│   ├── logic_blocks_manager.py       (управление Logic_Blocks)
│   │
│   ├── bot_top5.js                  (JS для TOP-5)
│   └── ...
│
├── html_interface/
│   ├── bot_analysis.html            (старый интерфейс)
│   └── ...
│
├── Logic_Blocks/                    (Модули знаний для AI)
│   ├── block_1_base.py
│   ├── block_2_optimize.py
│   ├── block_3_crisis.py
│   ├── block_4_volatility.py
│   ├── block_5_scale.py
│   ├── block_6_payouts.py
│   ├── block_7_analytics.py
│   ├── README.md
│   └── README_BLOCK_7.md
│
├── Logic_Blocks_Bot/                (Bot для Logic_Blocks)
│   ├── main.py
│   ├── monetization_loader.py
│   └── agents.py
│
├── AI_Memory/                       (Память AI)
│   └── create_ai_memory_db.py
│
├── Input_Reports/                   (Входящие CSV файлы)
│   ├── Traffichunt_14-26.xlsx       (пример MAIN)
│   └── январь_доп_1-13.xlsx         (пример PUSH/DL)
│
├── Archive/                         (Обработанные файлы)
│   └── ...
│
└── scripts/                         (Утилиты)
    ├── test_orphan_matching.py
    └── ...
```

---

# 6. API ENDPOINTS

## Существующие endpoints:

| Метод | Endpoint | Описание | Статус |
|-------|----------|---------|--------|
| POST | `/api/upload` | Загрузить CSV файл | ✅ |
| GET | `/api/metrics` | Получить метрики | ✅ |
| GET | `/api/orphans` | Список orphans | ✅ |
| GET | `/api/analysis-by-sources` | Анализ по источникам | ✅ |
| POST | `/api/ai-council/analyze-campaign` | AI анализ | ✅ |
| POST | `/api/user-decision` | User feedback | ✅ |
| GET | `/api/bot-top5` | TOP-5 кампании | ✅ |

## Новые endpoints (этап 1):

| Метод | Endpoint | Описание | Статус |
|-------|----------|---------|--------|
| POST | `/api/match-orphans` | **НОВЫЙ** — вручную запустить матчинг | ⏳ |

---

# 7. TESTING STRATEGY

## Unit Tests:
- `test_file_processor.py` — парсинг файлов
- `test_match_orphans.py` — логика матчинга
- `test_database.py` — работа с БД

## Integration Tests:
- Загрузка файлов → матчинг → проверка БД
- Проверка Real ROI расчетов

## E2E Tests:
- Полный цикл: загрузка → матчинг → AI анализ → рекомендации

---

# 8. CURRENT ISSUES & KNOWN BUGS

### 🔴 Critical:
- ❌ Endpoint `/api/match-orphans` не существует (ЭТАП 1)
- ❌ Кнопка "Проверить parents" не в dashboard (ЭТАП 2)

### 🟡 Important:
- ⚠️ Логирование неполное (ЭТАП 4)
- ⚠️ Logic_Blocks не подключены к AI Council (ЭТАП 5)

### 🟢 Minor:
- ℹ️ Старый `monetization_loader.py` в корне не используется
- ℹ️ Streamlit интерфейс заброшен (используем HTML)

---

# 9. DEPLOYMENT

## Development:
```bash
cd /Users/andreylp/Desktop/affiliate_brain_v1.5
python main.py
# Открить http://localhost:8000
```

## Production:
```bash
# Использовать systemd service или cron job
# Крутится 8 часов в день (как сказал пользователь)
```

---

# 10. GLOSSARY

| Термин | Определение |
|--------|-----------|
| **Token1** | ID компании (всегда начинается с цифр, может иметь суффикс) |
| **Parent** | Запись в `traffic_stats` (основной трафик) |
| **Orphan** | Запись в `orphans` (доп монетизация без parent) |
| **Match/Матчинг** | Процесс связывания orphan с parent по token1 |
| **Real ROI** | (Revenue - Cost) / Cost * 100% |
| **Traffic Source** | Источник трафика (Push, DL, Affmy и т.д.) |
| **Monetisation** | Дополнительная монетизация (ключевое слово в Traffic Source) |

---

# 11. NEXT STEPS FOR NEXT AGENT

1. ✅ **Прочитай этот PRD полностью**
2. ✅ **Следуй этапам разработки (1-5)**
3. ✅ **После каждого этапа проверяй работу**
4. ✅ **Логируй ошибки и проблемы**
5. ✅ **Если что-то непонятно — задай вопрос или обнови PRD**

---

**Автор:** GitHub Copilot (Claude Haiku 4.5)
**Дата обновления:** 29 января 2026
**Версия:** 2.0 (Полная roadmap)