"""
AI COUNCIL V2: Multi-Agent AI Analysis System
8 AI ролей для глубокого анализа кампаний и принятия решений о масштабировании
"""

import asyncio
import httpx
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dotenv import load_dotenv

# Загружаем .env
load_dotenv(override=True)


class AICouncilV2:
    """
    AI Council V2 - мульти-агентная система из 8 ролей:
    1. BOT PRO - аргументы ЗА масштабирование
    2. BOT CON - аргументы ПРОТИВ масштабирование
    3. Analyst - глубокий анализ метрик
    4. Strategist - стратегия масштабирования
    5. Risk Manager - поиск рисков
    6. Monetization - оптимизация доходов
    7. Visionary - прогноз ROI на 7 дней
    8. CEO - финальное решение (синтез всех мнений)
    """
    
    def __init__(self, db_path: str, config_path: str = None):
        """
        Args:
            db_path: путь к Affiliate_Data_Core.db
            config_path: путь к config/roles_config.json
        """
        self.db_path = db_path
        
        # Пути к конфигам
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "roles_config.json"
        
        self.config_path = Path(config_path)
        
        # Загружаем конфиги ролей
        self.roles_config = self._load_roles_config()
        
        # API ключи
        self.api_keys = {
            "openrouter": os.getenv("OPENROUTER_API_KEY", ""),
            "google": os.getenv("GOOGLE_API_KEY", ""),
            "groq": os.getenv("GROQ_API_KEY", ""),
            "deepseek": os.getenv("DEEPSEEK_API_KEY", "")
        }
        
        # Rate limiting (запросов в минуту)
        self.rate_limits = {
            "groq": 30,      # ~30 RPM
            "google": 15,    # 15 RPM для free tier
            "openrouter": 100,  # условно без лимитов
            "deepseek": 100
        }
        
        # Счетчики запросов (для rate limiting)
        self.request_counters = {
            "groq": [],
            "google": [],
            "openrouter": [],
            "deepseek": []
        }
    
    def _load_roles_config(self) -> Dict:
        """Загружает конфигурацию ролей из JSON"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            else:
                print(f"⚠️  Warning: {self.config_path} не найден. Используем дефолтный конфиг.")
                return self._get_default_config()
        except Exception as e:
            print(f"❌ Ошибка загрузки конфига: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Дефолтная конфигурация если файл не найден"""
        return {
            "bot_pro": {
                "provider": "openrouter",
                "model": "qwen/qwen-2.5-7b-instruct",
                "prompt": "You are BOT PRO - arguing FOR scaling."
            },
            "bot_con": {
                "provider": "openrouter",
                "model": "qwen/qwen-2.5-7b-instruct",
                "prompt": "You are BOT CON - arguing AGAINST scaling."
            },
            "analyst": {
                "provider": "openrouter",
                "model": "deepseek/deepseek-chat",
                "prompt": "You are an ANALYST - deep metrics analyzer."
            },
            "strategist": {
                "provider": "openrouter",
                "model": "qwen/qwen-2.5-72b-instruct",
                "prompt": "You are a STRATEGIST - scaling expert."
            },
            "risk": {
                "provider": "groq",
                "model": "llama-3.3-70b-versatile",
                "prompt": "You are a RISK MANAGER."
            },
            "monetization": {
                "provider": "groq",
                "model": "llama-3.3-70b-versatile",
                "prompt": "You are a MONETIZATION SPECIALIST."
            },
            "visionary": {
                "provider": "google",
                "model": "gemini-2.5-flash",
                "prompt": "You are a VISIONARY - forecasting ROI."
            },
            "ceo": {
                "provider": "google",
                "model": "gemini-2.5-flash",
                "prompt": "You are the CEO - making final decisions."
            }
        }
    
    async def _check_rate_limit(self, provider: str):
        """Проверяет rate limit и ждет если нужно"""
        now = datetime.now()
        limit = self.rate_limits.get(provider, 100)
        
        # Очищаем старые запросы (старше 1 минуты)
        self.request_counters[provider] = [
            ts for ts in self.request_counters[provider]
            if (now - ts).total_seconds() < 60
        ]
        
        # Проверяем лимит
        if len(self.request_counters[provider]) >= limit:
            # Ждем до истечения самого старого запроса
            oldest = min(self.request_counters[provider])
            wait_time = 60 - (now - oldest).total_seconds()
            
            if wait_time > 0:
                print(f"⏳ Rate limit для {provider}: ждем {wait_time:.1f}s...")
                await asyncio.sleep(wait_time)
        
        # Добавляем текущий запрос
        self.request_counters[provider].append(now)
    
    async def _call_api(self, provider: str, model: str, prompt: str, max_tokens: int = 500) -> Optional[str]:
        """
        Универсальный вызов API для любого провайдера
        
        Args:
            provider: openrouter, google, groq, deepseek
            model: название модели
            prompt: промпт для AI
            max_tokens: макс. токенов в ответе
            
        Returns:
            Ответ от AI или None при ошибке
        """
        
        # Проверяем rate limit
        await self._check_rate_limit(provider)
        
        # Получаем API ключ
        api_key = self.api_keys.get(provider)
        if not api_key:
            print(f"❌ API ключ для {provider} не найден")
            return None
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                
                # OpenRouter
                if provider == "openrouter":
                    headers = {
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https://affiliate-brain.com",
                        "X-Title": "Affiliate Brain v4"
                    }
                    payload = {
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": max_tokens
                    }
                    response = await client.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers=headers,
                        json=payload
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        return result.get("choices", [{}])[0].get("message", {}).get("content", "")
                    else:
                        print(f"❌ OpenRouter error {response.status_code}: {response.text[:200]}")
                        return None
                
                # Google AI
                elif provider == "google":
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                    payload = {
                        "contents": [{
                            "parts": [{"text": prompt}]
                        }],
                        "generationConfig": {
                            "maxOutputTokens": max_tokens
                        }
                    }
                    response = await client.post(url, json=payload)
                    
                    if response.status_code == 200:
                        result = response.json()
                        parts = result.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])
                        if parts:
                            return parts[0].get("text", "")
                        return None
                    else:
                        print(f"❌ Google error {response.status_code}: {response.text[:200]}")
                        return None
                
                # Groq
                elif provider == "groq":
                    headers = {
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    }
                    payload = {
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": max_tokens
                    }
                    response = await client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers=headers,
                        json=payload
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        return result.get("choices", [{}])[0].get("message", {}).get("content", "")
                    else:
                        print(f"❌ Groq error {response.status_code}: {response.text[:200]}")
                        return None
                
                # DeepSeek
                elif provider == "deepseek":
                    headers = {
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    }
                    payload = {
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": max_tokens
                    }
                    response = await client.post(
                        "https://api.deepseek.com/v1/chat/completions",
                        headers=headers,
                        json=payload
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        return result.get("choices", [{}])[0].get("message", {}).get("content", "")
                    else:
                        print(f"❌ DeepSeek error {response.status_code}: {response.text[:200]}")
                        return None
                
                else:
                    print(f"❌ Неизвестный провайдер: {provider}")
                    return None
        
        except Exception as e:
            print(f"❌ Exception при вызове {provider}: {e}")
            return None
    
    async def analyze_campaign(self, campaign_data: Dict) -> Dict:
        """
        Анализирует одну кампанию через все 8 ролей
        
        Args:
            campaign_data: dict с данными кампании:
                - campaign_id
                - campaign_name
                - current_metrics (ROI, profit, bot_score, etc.)
                - previous_metrics
                - deltas (изменения между периодами)
                
        Returns:
            dict с анализом от всех ролей + финальное решение CEO
        """
        
        print(f"\n{'='*60}")
        print(f"🔬 Анализируем кампанию: {campaign_data.get('campaign_name', 'Unknown')}")
        print(f"{'='*60}")
        
        # Запускаем все роли параллельно (кроме CEO - он последний)
        tasks = []
        
        roles_to_run = ["bot_pro", "bot_con", "analyst", "strategist", "risk", "monetization", "visionary"]
        
        for role in roles_to_run:
            config = self.roles_config.get(role, {})
            provider = config.get("provider", "openrouter")
            model = config.get("model", "")
            prompt_template = config.get("prompt", "")
            
            # Формируем промпт с данными кампании
            prompt = self._build_prompt(role, prompt_template, campaign_data)
            
            # Добавляем задачу
            task = self._call_role(role, provider, model, prompt)
            tasks.append(task)
        
        # Выполняем параллельно
        print(f"\n⚡ Запускаем {len(tasks)} ролей параллельно...")
        results = await asyncio.gather(*tasks)
        
        # Собираем результаты
        analysis = {}
        for role, result in zip(roles_to_run, results):
            analysis[role] = result
        
        # CEO делает финальное решение на основе всех мнений
        print(f"\n👑 CEO анализирует мнения всех ролей...")
        ceo_config = self.roles_config.get("ceo", {})
        ceo_prompt = self._build_ceo_prompt(ceo_config.get("prompt", ""), campaign_data, analysis)
        
        ceo_decision = await self._call_api(
            ceo_config.get("provider", "google"),
            ceo_config.get("model", "gemini-2.5-flash"),
            ceo_prompt,
            max_tokens=800
        )
        
        analysis["ceo"] = ceo_decision
        
        print(f"\n✅ Анализ завершен!")
        
        return {
            "campaign_id": campaign_data.get("campaign_id"),
            "campaign_name": campaign_data.get("campaign_name"),
            "analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _call_role(self, role: str, provider: str, model: str, prompt: str) -> Optional[str]:
        """Вызывает одну роль"""
        print(f"  📡 {role.upper()}: {provider}/{model.split('/')[-1][:20]}...")
        
        result = await self._call_api(provider, model, prompt, max_tokens=600)
        
        if result:
            print(f"  ✅ {role.upper()}: {len(result)} символов")
        else:
            print(f"  ❌ {role.upper()}: ошибка")
        
        return result
    
    def _build_prompt(self, role: str, template: str, campaign_data: Dict) -> str:
        """
        Формирует промпт для роли на основе шаблона и данных
        
        Args:
            role: название роли
            template: шаблон промпта из конфига
            campaign_data: данные кампании
            
        Returns:
            Готовый промпт
        """
        
        current = campaign_data.get("current_metrics", {})
        previous = campaign_data.get("previous_metrics", {})
        deltas = campaign_data.get("deltas", {})
        
        # Заменяем переменные в шаблоне
        prompt = template
        
        # Базовые метрики
        prompt = prompt.replace("{roi}", str(current.get("roi", 0)))
        prompt = prompt.replace("{profit}", str(current.get("profit", 0)))
        prompt = prompt.replace("{bot_score}", str(current.get("bot_score", 0)))
        prompt = prompt.replace("{stability_score}", str(current.get("stability_score", 0)))
        prompt = prompt.replace("{volatility}", str(current.get("volatility", 0)))
        
        # Периоды (для Analyst)
        prompt = prompt.replace("{current_metrics_json}", json.dumps(current, indent=2))
        prompt = prompt.replace("{previous_metrics_json}", json.dumps(previous, indent=2))
        
        # Для Strategist
        prompt = prompt.replace("{previous_roi}", str(previous.get("roi", 0)))
        prompt = prompt.replace("{current_roi}", str(current.get("roi", 0)))
        prompt = prompt.replace("{previous_trend}", "improving" if deltas.get("roi", 0) > 0 else "declining")
        prompt = prompt.replace("{current_trend}", "stable")
        
        # Для Monetization
        prompt = prompt.replace("{current_push}", str(current.get("push_revenue", 0)))
        prompt = prompt.replace("{current_addmon}", str(current.get("addmon_revenue", 0)))
        prompt = prompt.replace("{previous_push}", str(previous.get("push_revenue", 0)))
        prompt = prompt.replace("{previous_addmon}", str(previous.get("addmon_revenue", 0)))
        
        # Для Risk Manager
        prompt = prompt.replace("{full_campaign_data}", json.dumps(campaign_data, indent=2))
        
        # Для Visionary
        trend_data = campaign_data.get("trend_data", [])
        prompt = prompt.replace("{trend_data}", json.dumps(trend_data, indent=2))
        
        return prompt
    
    def _build_ceo_prompt(self, template: str, campaign_data: Dict, analysis: Dict) -> str:
        """Формирует промпт для CEO с мнениями всех ролей"""
        
        prompt = template
        
        # Мнения ролей (обрабатываем None значения)
        prompt = prompt.replace("{bot_pro_opinion}", analysis.get("bot_pro") or "No data available")
        prompt = prompt.replace("{bot_con_opinion}", analysis.get("bot_con") or "No data available")
        prompt = prompt.replace("{analyst_opinion}", analysis.get("analyst") or "No data available")
        prompt = prompt.replace("{strategist_opinion}", analysis.get("strategist") or "No data available")
        prompt = prompt.replace("{risk_opinion}", analysis.get("risk") or "No data available")
        prompt = prompt.replace("{monetization_opinion}", analysis.get("monetization") or "No data available")
        prompt = prompt.replace("{forecast_opinion}", analysis.get("visionary") or "No data available")
        
        # Дельты
        deltas = campaign_data.get("deltas", {})
        delta_summary = f"""
ROI: {deltas.get('roi', 0):+.1f}%
Profit: ${deltas.get('profit', 0):+.2f}
Bot Score: {deltas.get('bot_score', 0):+.1f}
        """
        
        prompt = prompt.replace("{delta_summary}", delta_summary)
        
        return prompt
    
    def get_status(self) -> Dict:
        """Возвращает статус AI Council"""
        return {
            "roles_configured": len(self.roles_config),
            "api_keys_available": {
                provider: bool(key) for provider, key in self.api_keys.items()
            },
            "rate_limits": self.rate_limits
        }


# Вспомогательные функции для тестирования

async def test_council():
    """Тестовый запуск AI Council"""
    
    council = AICouncilV2(db_path="Affiliate_Data_Core.db")
    
    # Тестовые данные кампании
    test_campaign = {
        "campaign_id": "TEST001",
        "campaign_name": "Test Campaign - Facebook Ads",
        "current_metrics": {
            "roi": 45.5,
            "profit": 523.50,
            "bot_score": 78.3,
            "stability_score": 85.0,
            "volatility": 12.5,
            "cost": 1200,
            "revenue": 1723.50,
            "clicks": 450,
            "conversions": 12
        },
        "previous_metrics": {
            "roi": 32.1,
            "profit": 345.20,
            "bot_score": 65.2,
            "cost": 1000,
            "revenue": 1345.20
        },
        "deltas": {
            "roi": 13.4,
            "profit": 178.30,
            "bot_score": 13.1
        },
        "trend_data": [
            {"date": "2026-01-15", "roi": 28.5},
            {"date": "2026-01-16", "roi": 32.1},
            {"date": "2026-01-17", "roi": 38.7},
            {"date": "2026-01-18", "roi": 42.3},
            {"date": "2026-01-19", "roi": 45.5}
        ]
    }
    
    # Запускаем анализ
    result = await council.analyze_campaign(test_campaign)
    
    print("\n" + "="*60)
    print("📊 РЕЗУЛЬТАТЫ АНАЛИЗА:")
    print("="*60)
    
    for role, opinion in result["analysis"].items():
        print(f"\n{role.upper()}:")
        print("-" * 40)
        print(opinion[:200] if opinion else "No response")
        print("...")
    
    return result


if __name__ == "__main__":
    # Запуск теста
    asyncio.run(test_council())
