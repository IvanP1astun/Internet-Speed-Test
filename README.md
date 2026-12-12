# Internet Speed Monitor

![CI](https://github.com/IvanP1astun/internet-speed-test/actions/workflows/ci.yml/badge.svg)

Настольное приложение (PyQt5) для измерения скорости интернета и хранения истории замеров.

## Возможности

- замер ping, download и upload через speedtest.net с выбором ближайших серверов;
- спидометры в реальном времени и индикатор состояния сети;
- история замеров в SQLite (`internet_speed_enhanced.db`, создаётся при первом запуске);
- графики и статистика за выбранный период (matplotlib + pandas);
- диалоги ошибок при таймаутах и отсутствии соединения.

## Запуск

Нужен Python 3.9+ и графическое окружение.

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python speed_monitor_gui.py
```

## Структура

- `speed_monitor_gui.py` — интерфейс и поток измерения;
- `speed_db.py` — работа с базой SQLite (покрыта тестами);
- `tests/` — тесты хранилища.

## Тесты

```bash
pip install pandas
python -m unittest discover -v tests
```
