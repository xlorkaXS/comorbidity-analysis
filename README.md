# Анализ коморбидности психических и соматических диагнозов

Проект по анализу сочетаний психиатрических и соматических диагнозов на основе кодов МКБ-10.

Репозиторий показывает подход к:

- нормализации текстовых полей с диагнозами;
- извлечению кодов МКБ-10 из полу-структурированного текста;
- построению матрицы коморбидности;
- формированию Excel-отчета;
- генерации графиков для первичного исследовательского анализа.

Для воспроизводимости в репозитории используется синтетический пример входных данных.

## Что внутри

```text
.
|-- data/
|   |-- raw/
|   |   `-- sample_diagnoses.csv
|   `-- processed/
|-- reports/
|-- src/
|   |-- build_comorbidity_matrix.py
|   |-- build_excel_report.py
|   |-- build_visualizations.py
|   `-- run_demo.py
|-- requirements.txt
`-- README.md
```

## Формат входных данных

CSV-файл должен содержать следующие поля:

- `rid`
- `main_text`
- `main_text_out`
- `comorbid_text`

## Быстрый старт

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/run_demo.py
```

## Пошаговый запуск

### 1. Построение матрицы коморбидности

```bash
python src/build_comorbidity_matrix.py ^
  --input data/raw/sample_diagnoses.csv ^
  --output data/processed/comorbidity_matrix.csv
```

### 2. Формирование Excel-отчета

```bash
python src/build_excel_report.py ^
  --input data/processed/comorbidity_matrix.csv ^
  --output reports/comorbidity_report.xlsx
```

### 3. Построение визуализаций

```bash
python src/build_visualizations.py ^
  --input data/processed/comorbidity_matrix.csv ^
  --output-dir reports
```

## Результаты

После запуска пайплайна будут созданы:

- `data/processed/comorbidity_matrix.csv`
- `reports/comorbidity_report.xlsx`
- `reports/somatic_comorbidity_pie.png`
- `reports/top_somatic_codes.png`

## Примеры графиков

![Круговая диаграмма структуры соматической коморбидности](reports/somatic_comorbidity_pie.png)

![Топ соматических кодов](reports/top_somatic_codes.png)

## Технологии

- Python
- pandas
- matplotlib
- seaborn
- openpyxl
