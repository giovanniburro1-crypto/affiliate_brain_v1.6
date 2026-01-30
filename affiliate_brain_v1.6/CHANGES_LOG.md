# 📋 CHANGELOG - AI Council Updates

## 🎯 Дата: 22.01.2026

### ✅ Исправлено:

#### 1. **Google AI Studio - Модель обновлена**
**Проблема:**
- `gemini-2.0-flash-exp` возвращал 429 Quota Exceeded
- Карточки агентов не работали с Google

**Решение:**
- ✅ Заменил `gemini-2.0-flash-exp` на `gemini-2.5-flash` (работает)
- ✅ Обновил `config/roles_config.json`:
  - `visionary.model`: `gemini-2.5-flash`
  - `ceo.model`: `gemini-2.5-flash`
- ✅ Обновил UI (`components/config_prompts.html`):
  - Добавил `gemini-2.5-flash` (Recommended)
  - Добавил `gemini-flash-latest`
  - Добавил `gemini-2.0-flash`
  - Добавил `gemini-2.5-pro`

#### 2. **BOT PRO и BOT CON - Добавлены в UI**
**Проблема:**
- В UI настройки ролей отсутствовали BOT PRO и BOT CON
- В конфиге были только 6 ролей (не хватало 2 для скрининга)

**Решение:**
- ✅ Добавил `bot_pro` в `config/roles_config.json`:
  - Provider: `openrouter`
  - Model: `qwen/qwen-2.5-7b-instruct`
  - Prompt: аргументы ЗА масштабирование
- ✅ Добавил `bot_con` в `config/roles_config.json`:
  - Provider: `openrouter`
  - Model: `qwen/qwen-2.5-7b-instruct`
  - Prompt: аргументы ПРОТИВ масштабирования
- ✅ Добавил карточки в UI (`components/config_prompts.html`):
  - BOT PRO карточка (👍 icon)
  - BOT CON карточка (👎 icon)
  - Поддержка всех провайдеров
  - Тест и сохранение конфигов
- ✅ Обновил `saveAllRoles()` - теперь сохраняет 8 ролей (включая bot_pro, bot_con)

#### 3. **Groq модели - Убраны устаревшие**
**Проблема:**
- `mixtral-8x7b-32768` - decommissioned
- `gemma-2-9b-it` - не существует

**Решение:**
- ✅ Убрал из списка моделей в UI
- ✅ Оставил только рабочие:
  - `llama-3.3-70b-versatile` (Recommended)
  - `llama-3.1-8b-instant` (Fast)

---

## 📊 Текущая конфигурация AI Council (8 ролей):

| Роль | Провайдер | Модель | Статус |
|------|-----------|--------|--------|
| **BOT PRO** | OpenRouter | `qwen/qwen-2.5-7b-instruct` | ✅ Настроен |
| **BOT CON** | OpenRouter | `qwen/qwen-2.5-7b-instruct` | ✅ Настроен |
| **Analyst** | OpenRouter | `deepseek/deepseek-chat` | ✅ Настроен |
| **Strategist** | OpenRouter | `qwen/qwen-2.5-72b-instruct` | ✅ Настроен |
| **Risk Manager** | OpenRouter | `mistralai/mistral-7b-instruct` | ✅ Настроен |
| **Monetization** | Groq | `llama-3.3-70b-versatile` | ✅ Настроен |
| **Visionary** | Google AI | `gemini-2.5-flash` | ✅ ИСПРАВЛЕН |
| **CEO** | Google AI | `gemini-2.5-flash` | ✅ ИСПРАВЛЕН |

---

## 🔧 Измененные файлы:

1. **config/roles_config.json**
   - Добавлены: `bot_pro`, `bot_con`
   - Обновлены: `visionary.model`, `ceo.model`

2. **components/config_prompts.html**
   - Добавлены карточки BOT PRO и BOT CON
   - Обновлены списки моделей для Google и Groq
   - Обновлена функция `saveAllRoles()`

3. **.env**
   - Обновлены все API ключи (OpenRouter, Google, Groq, DeepSeek)

---

## ✅ Протестировано:

### API Провайдеры:
- ✅ **OpenRouter**: работает (qwen-2.5-7b, qwen-2.5-72b, mistral-7b, deepseek-chat)
- ✅ **Google AI**: работает (gemini-2.5-flash, gemini-flash-latest)
- ✅ **Groq**: работает (llama-3.3-70b, llama-3.1-8b)
- ⚠️ **DeepSeek Direct**: требует баланс (доступен через OpenRouter)

### Тесты:
```bash
# Все провайдеры
python test_all_providers.py
✅ Работают: 3/4
⚠️  Частично: 1/4

# OpenRouter
python test_openrouter.py
✅ 4/4 модели работают

# Google AI
python test_google.py
✅ gemini-2.5-flash работает
⚠️ gemini-2.0-flash-exp - квота исчерпана

# Groq
python test_groq.py
✅ 2/2 модели работают
```

---

## 🚀 Следующие шаги:

1. ✅ Открыть http://127.0.0.1:8000/config-prompts
2. ✅ Проверить все 8 карточек ролей (включая BOT PRO и BOT CON)
3. ✅ Протестировать каждую роль через кнопку "🧪 Test"
4. ✅ Сохранить конфигурации через "💾 SAVE ALL CONFIGURATIONS"
5. ⏳ Создать `ai_council_new.py` с логикой мульти-агентной системы
6. ⏳ Интегрировать с Dashboard

---

## 📝 Примечания:

- Все API ключи валидные и работают
- Google AI имеет квоты (15 RPM для бесплатного tier)
- Groq очень быстрый (~30 RPM)
- OpenRouter универсальный и поддерживает все модели
- DeepSeek доступен через OpenRouter (не требует отдельного баланса)

---

**Статус:** ✅ Все критичные проблемы исправлены, система готова к тестированию через UI.
