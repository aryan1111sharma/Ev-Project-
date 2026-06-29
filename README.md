# Explainable AI-Based Diagnosis of EV DC Fast-Charging Initialization Failures using OCPP Logs

## Overview
This project builds a multi-class machine learning classifier to diagnose five types of EV DC fast-charging initialization failures using synthetic OCPP (Open Charge Point Protocol) log data. A Random Forest model is trained on 27 engineered features, and SHAP (SHapley Additive exPlanations) is applied to provide transparent, human-interpretable explanations for each prediction — directly supporting ethical and trustworthy AI deployment in smart-grid infrastructure.

An interactive **Streamlit dashboard** (`dashboard.py`) provides a full GUI for live prediction, dataset exploration, model performance analysis, SHAP visualizations, and an ethics & governance framework — all in one place.

## Problem Statement
EV DC fast-charging sessions can fail for multiple reasons — from communication timeouts between charger and cloud to safety cutoffs triggered by overcurrent events. Identifying the root cause quickly and transparently is critical for field engineers and fleet operators. This project automates that diagnosis while explaining *why* the model made each decision using XAI techniques.

---

## Project Structure

```
EV_Charging_CA03/
├── .streamlit/
│   └── config.toml              # Dark theme config for Streamlit
├── data/
│   └── ocpp_dataset.csv         # Synthetic OCPP dataset (1,200 sessions)
├── outputs/
│   ├── plots/                   # EDA & model evaluation plots (01–06)
│   ├── shap/                    # SHAP visualizations (07–10)
│   └── metrics.txt              # Accuracy, CV scores, classification report
├── report/
│   ├── CA03_Detailed_Report.docx
│   ├── CA03_Presentation.pptx
│   └── XAI_Assignment_04_IEEE.pdf
├── dashboard.py                 # Streamlit interactive dashboard (853 lines)
├── dashboard_utils.py           # Shared ML pipeline utilities for dashboard
├── ml_pipeline.py               # Standalone ML pipeline (generates outputs/)
├── generate_dataset.py          # Synthetic dataset generator
├── xai_assignment.py            # Fairness analysis on Adult Income dataset
├── interactive_demo.py          # CLI-based prediction demo
├── demo_test.py                 # Preset scenario tests
├── requirements.txt             # All dependencies with version pins
├── adult_cleaned_sample.csv     # Adult Income dataset sample (fairness demo)
└── approval_rate_comparison.png # Fairness analysis output chart
```

---

## Dataset Description
- **Source**: Synthetically generated OCPP log data (seed=42, reproducible)
- **Size**: 1,200 charging sessions × 28 columns
- **Target classes** (5):

| Label | Class Name            | Count | Percentage |
|-------|-----------------------|-------|------------|
| 0     | Success               | 480   | 40%        |
| 1     | Communication_Timeout | 240   | 20%        |
| 2     | Vehicle_Side_Abort    | 216   | 18%        |
| 3     | Charger_Fault         | 144   | 12%        |
| 4     | Safety_Cutoff         | 120   | 10%        |

**Key features include**: boot/authorize/start-transaction timings, energy delivered, peak current/voltage, SOC start/end, OCPP diagnostic flags (cable check, insulation, contactor), timeout counts, total OCPP messages, error codes, stop reasons, and 3 engineered features (`soc_delta`, `init_latency_total_s`, `energy_per_min`).

---

## ML Pipeline

1. **Data Generation** — Synthetic OCPP dataset with class-specific realistic distributions
2. **EDA** — Shape, dtypes, missing value check, class distribution visualization
3. **Preprocessing** — Label encoding of 4 categoricals + 3 engineered features
4. **Train/Test Split** — 80/20 stratified split (960 train / 240 test)
5. **Model Training** — Random Forest (200 trees, max_depth=12, class_weight=balanced)
6. **Cross-Validation** — 5-fold stratified CV on training set
7. **Evaluation** — Accuracy, classification report, confusion matrix, feature importances
8. **XAI with SHAP** — TreeExplainer: summary bar, beeswarm (2 classes), waterfall plot

---

## Results

| Metric            | Value    |
|-------------------|----------|
| Test Accuracy     | 98.75%   |
| CV Mean Accuracy  | 98.44%   |
| CV Std Deviation  | ± 0.74%  |
| Model             | Random Forest, 200 estimators, depth 12 |

---

## How to Run

### Prerequisites — install all dependencies

```bash
pip install -r requirements.txt
```

> **Conda users:** activate your environment first:
> ```bash
> conda activate sentrade_mlops
> pip install -r requirements.txt
> ```

### Step 1 — Generate the dataset *(skip if `data/ocpp_dataset.csv` already exists)*

```bash
python generate_dataset.py
```

### Step 2 — Run the ML pipeline *(generates all plots and metrics)*

```bash
python ml_pipeline.py
```

This populates `outputs/plots/`, `outputs/shap/`, and `outputs/metrics.txt`.

### Step 3 — Launch the interactive dashboard

```bash
streamlit run dashboard.py
```

Opens automatically at **http://localhost:8501**. First load takes ~20–30 seconds (model training + SHAP warm-up). All subsequent navigation is instant (cached).

### Optional — Run the fairness analysis

```bash
python xai_assignment.py
```

Generates `approval_rate_comparison.png` shown in the Ethics & Governance section of the dashboard.

---

## Dashboard Sections

| Section | Description |
|---------|-------------|
| **📊 Overview** | Hero metrics, class distribution donut chart, pipeline architecture diagram |
| **🔍 Dataset Explorer** | Filter by failure type / vendor / EV model; raw data table, feature box plots, categorical breakdowns |
| **⚡ Live Prediction** | Configure 24 session parameters or load a preset, get instant diagnosis with SHAP waterfall + top-5 contributing factors |
| **📈 Model Insights** | Confusion matrix, feature importance (top 15), SHAP summary/beeswarm plots, 5-fold CV bar chart |
| **⚖️ Ethics & Governance** | AI governance framework (4 cards), ART framework, fairness analysis demo (Adult Income dataset) |

### Preset Scenarios available in Live Prediction

| Preset | Expected Diagnosis |
|--------|--------------------|
| Success (normal full-charge session) | ✅ Success |
| Communication_Timeout (OCPP handshake failure) | ⏱ Communication_Timeout |
| Vehicle_Side_Abort (EV refused charge, zero current) | 🚗 Vehicle_Side_Abort |
| Charger_Fault (ground fault, contactor failed) | ⚡ Charger_Fault |
| Safety_Cutoff (insulation fault + high temperature) | 🛡 Safety_Cutoff |

---

## Output Files

### `outputs/plots/`
| File | Description |
|------|-------------|
| `01_class_distribution.png` | Bar chart of session counts per failure class |
| `02_correlation_heatmap.png` | Seaborn heatmap of feature correlations |
| `03_confusion_matrix.png` | Confusion matrix with test accuracy in title |
| `04_cv_scores.png` | 5-fold CV accuracy bars with mean line |
| `05_feature_importance_rf.png` | Top 15 features by Random Forest importance |
| `06_feature_boxplots.png` | Timeout count, init latency, energy distributions by class |

### `outputs/shap/`
| File | Description |
|------|-------------|
| `07_shap_summary_bar.png` | Mean SHAP importance across all 5 classes |
| `08_shap_beeswarm_Success.png` | SHAP beeswarm for successful sessions |
| `09_shap_beeswarm_CommTimeout.png` | SHAP beeswarm for communication timeout sessions |
| `10_shap_waterfall_sample.png` | Waterfall explanation for one Communication_Timeout prediction |

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| streamlit | 1.39.0 | Interactive dashboard |
| plotly | 5.24.1 | Interactive charts |
| Pillow | 10.4.0 | Loading SHAP PNG images |
| shap | 0.51.0 | XAI explanations |
| scikit-learn | ≥1.8.0 | Random Forest, metrics, CV |
| pandas | ≥2.2.3 | Data handling |
| numpy | ≥2.4.0 | Numerical ops |
| matplotlib | ≥3.10.0 | SHAP waterfall plots |
| seaborn | ≥0.13.2 | Correlation heatmap |

> **Compatibility note:** This dashboard targets Streamlit **1.39.0**. `st.image()` uses `use_column_width=True` (not `use_container_width`) for compatibility with this version.

---

## XAI Explanation

SHAP (TreeExplainer) reveals the decision logic of the Random Forest:

- **`timeout_count`** and **`init_latency_total_s`** are the strongest predictors of `Communication_Timeout` — high values push predictions strongly toward this class.
- **`energy_delivered_kwh`** and **`session_duration_min`** are top drivers for distinguishing `Success` from failure classes.
- **`peak_voltage_V`** and **`peak_current_A`** dominate `Safety_Cutoff` predictions.
- **`error_code_enc`** and **`stop_reason_enc`** provide near-perfect discriminative signal when present.
- The waterfall plot (Plot 10) provides an instance-level breakdown for a single `Communication_Timeout` prediction, enabling auditable and explainable AI decisions.

---

## Ethics & Governance

This project applies a responsible AI framework across four dimensions:

- **Policy & Regulation** — GDPR compliance, EU AI Act (high-risk classification), mandatory bias audits
- **Risk Management** — Misclassification flagged as HIGH safety risk; threshold-tuning for critical classes
- **Auditing & Monitoring** — Quarterly fairness audits on vendor/model distributions; full model cards & decision logs
- **Human-in-the-Loop** — Borderline predictions (confidence 0.45–0.55) require human review; appeals mechanism for operators

Fairness is also demonstrated via a separate analysis on the Adult Income dataset (Demographic Parity / Statistical Parity Difference by gender).

---

## Course Info

| Field | Detail |
|-------|--------|
| Course | TEE7409 – AI System Design with Ethics |
| Assignment | CA-03 (20 Marks) — PPT + Detailed Report |
| Student | Aryan Sharma · M.Tech AI/ML |
| Institute | Symbiosis Institute of Technology |
| ML Model | Random Forest Classifier (scikit-learn) |
| XAI Method | SHAP TreeExplainer |
| Dataset | Synthetic OCPP Logs (1,200 sessions, 5 classes) |
