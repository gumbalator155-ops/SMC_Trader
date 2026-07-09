# SMC_Trader

Профессиональный каркас торгового советника на Python для MetaTrader 5, ориентированный на дальнейшую реализацию Smart Money Concept.

## Статус

Этап 1: реализована только инфраструктура.

- стратегия не реализована;
- торговля не реализована;
- анализ рынка не реализован;
- подключение к MetaTrader 5 выполняется через официальный пакет `MetaTrader5`.

## Быстрый старт

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python main.py
```

На Windows с установленным терминалом MetaTrader 5 пакет `MetaTrader5` будет установлен из `requirements.txt`. На других платформах зависимость помечена условным маркером, чтобы инфраструктурные тесты могли запускаться без терминала.

## Переменные окружения

```bash
export SMC_MT5_LOGIN="123456"
export SMC_MT5_PASSWORD="password"
export SMC_MT5_SERVER="Broker-Server"
export SMC_MT5_SYMBOL="EURUSD"
export SMC_MT5_TIMEFRAME="M15"
```

Пароли и другие секреты не должны храниться в коде или документации.

## Тесты

```bash
pytest
```

## Документация

- `docs/ARCHITECTURE.md` — архитектура проекта;
- `docs/ROADMAP.md` — этапы разработки;
- `docs/AGENTS.md` — роли участников;
- `docs/STRATEGY.md` — статус стратегии;
- `docs/DECISIONS.md` — архитектурные решения.
