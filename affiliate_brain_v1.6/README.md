## affiliate_brain_v4

Проект для анализа affiliate-данных и генерации отчетов/рекомендаций.

### Быстрый старт

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Структура

- `main.py`: точка входа
- `components/`: модули логики и HTML-дашборды
- `Logic_Blocks/`: блоки правил/логики
- `Bot_Engine/` и `Logic_Blocks_Bot/`: бот-логика и паттерны

### Примечания

- Локальные базы/отчеты (`*.db`, `*.xlsx`) исключены из git через `.gitignore`.
