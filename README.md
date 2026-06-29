# RetailPulse

RetailPulse is a Streamlit dashboard for retail analytics. It brings customer segmentation, demand forecasting, churn analysis, and inventory planning into one place.

The repository already includes the processed datasets and model artifacts used by the dashboard, so you can run it without rebuilding everything from scratch.

## What’s inside

- `dashboard/app.py` and the pages under `dashboard/pages/` for the Streamlit app
- `src/` for the data prep, segmentation, forecasting, churn, and inventory code
- `notebooks/` for the analysis and model-building notebooks
- `data/`, `models/`, and `reports/` for inputs, saved artifacts, and figures

## Setup

```bash
git clone https://github.com/Trushar30/RetailPulse.git
cd RetailPulse
python -m venv .venv
source .venv/bin/activate

# For running the dashboard only (lightweight dependencies):
pip install -r requirements.txt

# OR for rebuilding models / running the notebooks (includes PyTorch, Prophet, etc.):
pip install -r requirements-dev.txt
```


## Run the dashboard

```bash
streamlit run dashboard/app.py
```

That opens the app locally at `http://localhost:8501`.

## Rebuilding the pipeline

If you want to regenerate the data or model outputs, run the notebooks in order:

1. `01_EDA_and_Data_Cleaning.ipynb`
2. `02_Customer_Segmentation.ipynb`
3. `03_Demand_Forecasting.ipynb`
4. `04_Churn_Prediction.ipynb`
5. `05_Inventory_Optimization.ipynb`

## Notes

- The project uses Streamlit for the UI and Python for the analysis code.
- The `data/processed/`, `models/`, and `reports/figures/` folders are kept in the repo so the app has something to load right away.
- Large raw datasets and generated MLflow runs are ignored in git.

*Built with ❤️ using Python, Streamlit, and modern data science practices.*
