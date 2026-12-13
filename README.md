# ОКИТ. Домашнее задание 6

[![Static analysis](https://github.com/nikkol615/hse-okit-task6/actions/workflows/static-analysis.yml/badge.svg)](https://github.com/nikkol615/hse-okit-task6/actions/workflows/static-analysis.yml)

Python-клиент регистрирует пользователя, открывает и закрывает сессию, запрашивает баланс, пополняет счёт и снимает деньги. Тесты проверяют клиент на моках и с Java-сервером из задания.

[Разбор ошибок](REPORT.md) содержит результаты до и после правок. В [GitHub Actions](https://github.com/nikkol615/hse-okit-task6/actions/workflows/static-analysis.yml) откройте нужный запуск. В разделе Summary виден вывод команд, а в Artifacts лежит архив `static-analysis` с файлом `static-analysis.md`.

## Локальный запуск

Понадобятся Python 3.12 и Java 21. Команда `java` должна быть в PATH. В корне проекта выполните команды по порядку.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
black --check --diff .
flake8 src --extend-ignore=CCR001
flake8 src --max-cognitive-complexity=7 --select=CCR001
pyrefly check
vulture src vulture_whitelist.py
vulture tests vulture_tests_whitelist.py
bandit -r src
bandit -r tests --baseline reports/bandit-tests.json
python -m pytest -q
```

По умолчанию pytest запускает сервер на свободном порту с временной базой и останавливает его после трёх системных тестов. Если задана переменная `SERVER_URL`, тесты подключатся к указанному серверу и создадут там тестовые аккаунты. Для запуска без сервера используйте `python -m pytest -q -k 'not TestServerClientSystem'`.

Чтобы увидеть все предупреждения по тестам, запустите `vulture tests` и `bandit -r tests` отдельно. Причины ненулевых кодов возврата этих двух диагностических команд разобраны в [отчёте](REPORT.md#проверка-тестов).
