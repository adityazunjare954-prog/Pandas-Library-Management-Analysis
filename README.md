
# Pandas Library Management Analysis

## Project Overview
A Library Management System data analysis project using
Python and Pandas.

## Features
- Load CSV datasets
- Handle missing values
- Remove duplicate records
- Clean inconsistent data
- Perform exploratory data analysis
- Group data by category
- Analyze popular books
- Calculate library statistics
- Generate CSV and JSON reports
- Automated Pytest testing
- GitHub Actions integration

## Technologies
- Python
- Pandas
- NumPy
- Pytest
- Matplotlib
- GitHub Actions

## Installation

```bash
python -m venv venv
pip install -r requirements.txt
```

## Run Application

```bash
python main.py
```

## Run Tests

```bash
python -m pytest -v
```

## Coverage Report

```bash
python -m pytest --cov=src.analysis --cov-report=term-missing
```

## HTML Coverage

```bash
python -m pytest --cov=src.analysis --cov-report=html
```

Open htmlcov/index.html to view the coverage report.

## Generated Reports

The reports folder contains:
- cleaned_books.csv
- cleaned_borrow_records.csv
- category_analysis.csv
- popular_books.csv
- library_summary.json

## Automation
GitHub Actions automatically runs the tests whenever
code is pushed or a pull request is created.

## Author
Aditya Zunjare

## Internship
Day 8 - Task 2: Pandas Exploratory Data Analysis
