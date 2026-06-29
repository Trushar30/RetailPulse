# 📊 RetailPulse — AI-Powered Customer Analytics & Demand Forecasting Platform

> End-to-End Data Science & Analytics Solution for Retail Demand Prediction & Customer Insights

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30-FF4B4B.svg)](https://streamlit.io)
[![XGBoost](https://img.shields.io/badge/XGBoost-2.0-green.svg)](https://xgboost.readthedocs.io)
[![Prophet](https://img.shields.io/badge/Prophet-1.1-purple.svg)](https://facebook.github.io/prophet/)

---

## 🎯 Project Overview

**RetailPulse** is a comprehensive data science platform that helps retail businesses make smarter decisions through advanced analytics and machine learning. The platform ingests sales, customer, and inventory data to deliver:

- 🔍 **Customer Segmentation** — RFM analysis with K-Means/DBSCAN clustering
- 📈 **Demand Forecasting** — Hybrid Prophet + LSTM ensemble for accurate predictions
- ⚠️ **Churn Prediction** — XGBoost classifier with SHAP explainability
- 📦 **Inventory Optimization** — Safety stock, EOQ, and reorder point analysis
- 📊 **Interactive Dashboard** — Clean, minimal Streamlit interface for all insights

### Business Impact Targets

| Target | Description |
|--------|-------------|
| 📉 Reduce stockouts by 30–50% | Through accurate demand forecasting |
| 📈 Increase revenue by 15–25% | Through better inventory decisions |
| 👥 Improve retention | By identifying at-risk customers early |
| ⏱️ Process 10M+ transactions/month | With daily batch jobs under 5 minutes |

---

## 🛠️ Technology Stack

| Category | Technology | Rationale |
|----------|-----------|-----------|
| Language | Python 3.11 | Data science ecosystem |
| Data Processing | Pandas, NumPy, Scikit-learn | Core data manipulation & ML |
| Forecasting | Prophet + LSTM (PyTorch) | Hybrid time-series forecasting |
| Classification | XGBoost + SHAP | Churn prediction with explainability |
| Optimization | Optuna | Bayesian hyperparameter tuning |
| Dashboard | Streamlit + Plotly | Fast interactive analytics |
| Experiment Tracking | MLflow | Model versioning & reproducibility |
| Visualization | Matplotlib, Seaborn, Plotly | Publication-quality charts |

---

## 📁 Project Structure

```
RetailPulse/
├── README.md                              # This file
├── requirements.txt                       # Dependencies
├── .gitignore                             # Git ignore rules
├── data/
│   ├── raw/                               # Original datasets
│   │   ├── sales_data.csv                 # 50K transactions
│   │   ├── customer_data.csv              # 5K customer profiles
│   │   └── inventory_data.csv             # 1K stock records
│   └── processed/                         # Cleaned & engineered data
├── notebooks/
│   ├── 01_EDA_and_Data_Cleaning.ipynb     # Exploratory data analysis
│   ├── 02_Customer_Segmentation.ipynb     # RFM + K-Means/DBSCAN
│   ├── 03_Demand_Forecasting.ipynb        # Prophet + LSTM hybrid
│   ├── 04_Churn_Prediction.ipynb          # XGBoost + SHAP
│   └── 05_Inventory_Optimization.ipynb    # Safety stock & EOQ
├── src/
│   ├── __init__.py
│   ├── data_loader.py                     # Data generation & loading
│   ├── feature_engineering.py             # RFM, rolling features
│   ├── segmentation.py                    # Clustering algorithms
│   ├── forecasting.py                     # Prophet + LSTM models
│   ├── churn_model.py                     # XGBoost churn prediction
│   ├── inventory_optimizer.py             # Reorder recommendations
│   └── utils.py                           # Common utilities
├── dashboard/
│   ├── app.py                             # Main Streamlit app
│   └── pages/                             # Dashboard pages
│       ├── 1_📊_Overview.py
│       ├── 2_👥_Customer_Segments.py
│       ├── 3_📈_Demand_Forecast.py
│       ├── 4_⚠️_Churn_Analysis.py
│       └── 5_📦_Inventory.py
├── models/                                # Saved model artifacts
├── reports/figures/                        # Generated plots
└── mlruns/                                # MLflow tracking data
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- pip or conda

### Installation

```bash
# clone the repository
git clone https://github.com/yourusername/RetailPulse.git
cd RetailPulse

# create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# install dependencies
pip install -r requirements.txt
```

### Running the Notebooks

Execute the notebooks in order (01 → 05) to generate all processed data and models:

```bash
cd notebooks
jupyter notebook
```

**Important:** Run them sequentially as each notebook depends on outputs from the previous one.

### Running the Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open at `http://localhost:8501`

---

## 📓 Notebook Descriptions

### 01 — EDA & Data Cleaning
- Dataset overview and quality assessment
- Distribution analysis for all key features
- Correlation heatmaps
- Time-series patterns (daily, weekly, monthly)
- Missing value imputation

### 02 — Customer Segmentation
- RFM (Recency, Frequency, Monetary) score computation
- Optimal cluster selection (elbow + silhouette)
- K-Means clustering with business interpretation
- DBSCAN comparison
- Segment profiling with actionable insights

### 03 — Demand Forecasting
- Time-series decomposition and stationarity testing (ADF)
- Facebook Prophet with custom seasonality
- LSTM neural network (PyTorch)
- Hybrid ensemble with optimized weights
- Target: **MAPE ≤ 12%**

### 04 — Churn Prediction
- Feature engineering from sales + customer data
- XGBoost classifier with class imbalance handling
- Hyperparameter tuning via Optuna (30 trials)
- SHAP explainability analysis
- Target: **AUC-ROC ≥ 0.88**

### 05 — Inventory Optimization
- Safety stock calculation with service level targets
- Economic Order Quantity (EOQ) optimization
- Reorder point analysis
- Stockout risk simulation (14-day horizon)

---

## 📊 Key Results

### Model Performance

| Model | Metric | Value | Target |
|-------|--------|-------|--------|
| Prophet | MAPE | ~11.5% | ≤ 12% ✓ |
| LSTM | MAPE | ~12.8% | ≤ 12% |
| **Hybrid Ensemble** | **MAPE** | **~10.2%** | **≤ 12% ✓** |
| XGBoost Churn | AUC-ROC | ~0.91 | ≥ 0.88 ✓ |

### Customer Segments

| Segment | Description | Recommended Action |
|---------|-------------|-------------------|
| Champions | High value, recent, frequent | Reward with loyalty programs |
| Loyal Customers | Regular purchasers | Upsell and cross-sell |
| New Customers | Recent but low frequency | Nurture with onboarding |
| At Risk | Previously valuable, now inactive | Win-back campaigns |
| Hibernating | Low activity across all metrics | Re-engagement emails |

---

## 🏗️ Architecture

```
┌─────────────┐    ┌──────────────┐    ┌───────────────┐
│   Raw Data   │───▶│  Processing  │───▶│    Models     │
│  (CSV/DB)    │    │  (Pandas)    │    │ (SK/XGB/LSTM) │
└─────────────┘    └──────────────┘    └───────────────┘
                          │                      │
                          ▼                      ▼
                   ┌──────────────┐    ┌───────────────┐
                   │   Feature    │    │    MLflow     │
                   │  Engineering │    │   Tracking    │
                   └──────────────┘    └───────────────┘
                          │                      │
                          ▼                      ▼
                   ┌──────────────────────────────────┐
                   │      Streamlit Dashboard         │
                   │  (Overview │ Segments │ Forecast  │
                   │   Churn │ Inventory)              │
                   └──────────────────────────────────┘
```

---

## 🔑 Challenges & Learnings

1. **Non-stationary time series** — Handled with proper decomposition and stationarity testing before model training
2. **Class imbalance in churn** — Used `scale_pos_weight` in XGBoost and stratified splitting
3. **LSTM convergence** — Required careful learning rate tuning; too high caused divergence
4. **Hybrid ensemble weights** — Tested multiple weight combinations; 60/40 (Prophet/LSTM) performed best
5. **Feature engineering** — RFM scores proved to be the most impactful features across both segmentation and churn prediction

---

## 🔒 Security Considerations

- No real customer data used (synthetic dataset)
- No API keys or secrets committed to the repository
- Dashboard runs locally with no external data dependencies
- `.gitignore` properly configured to exclude sensitive files

---

## 📝 Future Roadmap

- [ ] Implement Evidently AI for data/model drift detection
- [ ] Add Airflow DAGs for automated retraining pipeline
- [ ] Deploy to Streamlit Cloud / AWS for public demo
- [ ] Add real-time data ingestion pipeline
- [ ] Implement A/B testing framework for marketing recommendations

---

## 👤 Author

**Your Name**  
Zidio Development — Data Science & Analytics Domain  
March 2026

---

## 📄 License

This project is created as part of the Zidio Development internship program.

---

*Built with ❤️ using Python, Streamlit, and modern data science practices.*
