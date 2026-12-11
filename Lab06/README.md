# Лабораторна №6. Прогноз ціни будинку

Запускай команди з папки, що містить цей файл. Перевірено на Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.pipeline.trainer
.\.venv\Scripts\python.exe -m src.pipeline.verify
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn src.api.app:app --reload
```

Навчання за замовчуванням завантажує Ames Housing з OpenML (house_prices, ID 42165).
Якщо маєш локальні дані, додай `--csv шлях/до/train.csv` до команди навчання.
Після запуску сервера відкрий [Swagger UI](http://127.0.0.1:8000/docs).
Готовий приклад запиту є в `tests/test_api.py` (словник `HOUSE`).

| Файл або папка | Призначення |
|---|---|
| `notebooks/01_eda.ipynb` | Розвідувальний аналіз навчальної підмножини |
| `src/data/` | Завантаження даних і розподіл 70/15/15 |
| `src/preprocessing/`, `src/features/`, `src/scaling/` | Підготовка, відбір і масштабування ознак |
| `src/models/` | Три моделі, спільний інтерфейс і фабрика |
| `src/pipeline/trainer.py` | Навчання, порівняння експериментів за MAE на validation та оцінка переможця на test |
| `src/repository/local.py` | Збереження та завантаження артефактів |
| `src/services/prediction_service.py` | Фасад прогнозування |
| `src/api/` | FastAPI, Pydantic і підключення сервісу |
| `tests/` | Перевірки API |

Після навчання в `artifacts/v1/` з'являться модель, схема ознак, метадані, результати всіх експериментів та два графіки за тестовою вибіркою. Щоб підключити модель або засіб масштабування, додай модуль із конструктором, вкажи його шлях у `models` або `scalers` у `configs/config.yaml` і додай відповідну пару до `candidates`.
