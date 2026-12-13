# Результаты проверок

Дата запуска (UTC) 2026-12-13 14:01:45

Версия проекта `local`

Python 3.12.9

## 1. Black

```text
$ black --check --diff .
All done! ✨ 🍰 ✨
19 files would be left unchanged.

```

Код возврата `0`

## 2. Flake8

```text
$ flake8 src --extend-ignore=CCR001

```

Код возврата `0`

## 3. Когнитивная сложность

```text
$ flake8 src --max-cognitive-complexity=7 --select=CCR001

```

Код возврата `0`

## 4. Pyrefly

```text
$ pyrefly check
 INFO Checking project configured at `./pyrefly.toml`
 INFO 0 errors

```

Код возврата `0`

## 5.1. Vulture (src)

```text
$ vulture src vulture_whitelist.py

```

Код возврата `0`

## 5.2. Vulture (tests)

```text
$ vulture tests vulture_tests_whitelist.py

```

Код возврата `0`

## 6.1. Bandit (src)

```text
$ bandit -r src
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.9
Run started:2026-12-13 14:01:46.797141+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 484
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

```

Код возврата `0`

## 6.2. Bandit (tests)

```text
$ bandit -r tests --baseline reports/bandit-tests.json
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.9
Run started:2026-12-13 14:01:46.966536+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1353
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 198
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 32
		High: 166
Files skipped (0):

```

Код возврата `0`

## 7. pytest

```text
$ python -m pytest -q
........................................................................ [ 79%]
...................                                                      [100%]
91 passed in 6.12s

```

Код возврата `0`
