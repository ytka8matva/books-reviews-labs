# Отзывы о книгах · вариант 9

Цель исследования — сравнить длину отзывов по оценкам и предсказать оценку 4–5 по признакам текста. На тесте из 7 237 отзывов логистическая регрессия получила F1 macro 0,594. Базовый прогноз получил 0,445.

## Запуск в Windows
Открыть папку проекта в VS Code с расширениями Python и Jupyter. Из корня в PowerShell в новом клоне выполнить:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:BOOK_DATA = "$PWD\data"
python sample.py "D:\Books_rating.csv.zip"
python prepare.py "D:\Books_rating.csv.zip"
python -m src.features
python -m src.models
python -m pytest -q
python -m uvicorn src.api.main:app
```
Заменить путь к архиву своим. Нужен ZIP с Books_rating.csv по схеме [DATASET.md](DATASET.md). При повторном запуске достаточно активировать окружение, указать тот же BOOK_DATA и запустить сервер. Открыть http://127.0.0.1:8000/docs. В другом терминале из корня:

```powershell
.\.venv\Scripts\python.exe -m src.desktop.app
```
Нажать «Прогноз». Ожидается класс 4–5. Для статистики ввести группу от 1 до 5. Остановить сервис сочетанием Ctrl+C.

![Окно](figures/window.png)

## Расчёты
1. [ЛР1](notebooks/01_overview.ipynb) · [Очистка](notebooks/02_cleaning.ipynb) · [Colab](notebooks/colab.ipynb). python bench.py сравнивает форматы на локальном срезе. python database.py создаёт новую books9.sqlite и не перезаписывает существующую. Для python compare.py задать переменную BOOK_DSN PostgreSQL. Измерения используют временные таблицы.
2. [ЛР2](notebooks/03_eda.ipynb). python analysis.py строит графики и проверяет [гипотезы](hypotheses.md).
3. [Статистика](notebooks/04_stats.ipynb) · [Ряд](notebooks/05_series.ipynb) · [Признаки](notebooks/06_features.ipynb) · [Кластеры](notebooks/07_clusters.ipynb) · [Модели](notebooks/08_models.ipynb). python explore.py формирует словари и кластеры. [Словарь](FEATURES.md).
4. [API](src/api/main.py) · [Клиент](src/desktop/client.py) · [Окно](src/desktop/app.py) · [Тесты](tests/test_api.py). При 503 пересобрать модели и перезапустить сервис. Витрина и модели не входят в Git. Блокноты читают результаты сценариев из figures.

