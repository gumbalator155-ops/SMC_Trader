# Архитектура SMC_Trader

## Назначение

SMC_Trader — каркас профессионального торгового советника на Python для MetaTrader 5. Текущий этап реализует только инфраструктуру: запуск приложения, конфигурацию, логирование, подключение к терминалу MT5 и корректное завершение.

Стратегия, анализ рынка и торговые операции на этом этапе намеренно не реализованы.

## Принципы

- Python 3.12+.
- Официальный пакет `MetaTrader5` для работы с терминалом.
- PEP8, type hints и docstrings.
- Отсутствие `print()` — весь вывод проходит через `logging`.
- Отсутствие мартингейла, усреднения и рекурсивных торговых алгоритмов.
- Отсутствие торговых действий в инфраструктурном слое.
- Конфигурация через типизированные `dataclass` и переменные окружения.

## Структура проекта

```text
SMC_Trader/
    config/
        settings.py
    docs/
        AGENTS.md
        ARCHITECTURE.md
        DECISIONS.md
        ROADMAP.md
        STRATEGY.md
    logs/
    tests/
    src/
        core/
        data/
        execution/
        indicators/
        mt5/
        risk/
        strategy/
        utils/
    main.py
    requirements.txt
```

## Слои

### `main.py`

Точка входа. Создаёт `Application`, запускает жизненный цикл и возвращает код завершения процесса.

### `config/settings.py`

Содержит типизированные настройки:

- доступ к MT5: логин, пароль, сервер;
- рыночный контекст: символ, таймфрейм, количество баров;
- риск и magic number для будущих этапов;
- пути проекта;
- параметры логирования.

Настройки могут быть переопределены переменными окружения:

- `SMC_MT5_LOGIN`
- `SMC_MT5_PASSWORD`
- `SMC_MT5_SERVER`
- `SMC_MT5_SYMBOL`
- `SMC_MT5_TIMEFRAME`
- `SMC_MT5_RATES_COUNT`
- `SMC_MT5_TIMEOUT_MS`
- `SMC_RISK_PER_TRADE`
- `SMC_MAGIC_NUMBER`
- `SMC_LOG_LEVEL`
- `SMC_LOG_FILE`
- `SMC_LOGS_DIR`

### `src/core/Application`

Управляет жизненным циклом приложения:

1. старт инфраструктуры;
2. валидация конфигурации;
3. инициализация подключения к MT5;
4. проверка терминала и счёта;
5. корректное закрытие соединения.

### `src/mt5/MT5Connector`

Безопасная обёртка над официальным пакетом `MetaTrader5`. Реализованные методы:

- `initialize()`;
- `shutdown()`;
- `account_info()`;
- `terminal_info()`;
- `get_rates()`;
- `symbol_info()`;
- `symbol_tick()`;
- `check_connection()`.

Торговые методы отсутствуют намеренно.

### `src/utils/LoggerFactory`

Настраивает единый логгер проекта с двумя обработчиками:

- консоль;
- файл в каталоге `logs/`.

### Зарезервированные пакеты

Пакеты `strategy`, `execution`, `risk`, `indicators`, `data` созданы как точки расширения для следующих этапов.

## Поток выполнения

```text
main.py
  -> Application.create()
      -> AppSettings.from_env()
      -> LoggerFactory.configure()
      -> MT5Connector(...)
  -> Application.run()
      -> settings.validate()
      -> connector.initialize()
      -> connector.check_connection()
      -> connector.shutdown()
```

## Ошибки

Каждый инфраструктурный компонент перехватывает исключения, пишет ошибку в лог и возвращает понятный результат: `bool`, `dict | None`, `list[dict]` или код завершения.
