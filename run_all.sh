#!/usr/bin/env bash
set -e
python src/01_health_score.py
python src/02_churn_model.py
python src/03_segmentation.py
python src/04_charts.py
python src/05_powerbi_export.py
