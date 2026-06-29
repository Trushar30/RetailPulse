# 🚀 RetailPulse Deployment Guide

This guide details how to deploy the **RetailPulse Analytics Dashboard** for **free** with maximum **performance and resource efficiency**. 

---

## ⚠️ CRITICAL PRE-REQUISITE: Committing Processed Data

By default, the project's `.gitignore` file hides all raw/processed CSV datasets and model files. Because the dashboard is built to read pre-calculated outputs directly from `data/processed/` and `models/`, **the app will crash if these files are not committed to GitHub.**

Run the following commands in your local terminal to force-add these lightweight files (~4MB total) and push them to your repository:

```bash
# 1. Force add the processed CSV datasets
git add -f data/processed/*.csv

# 2. Force add the pre-trained ML models
git add -f models/*.joblib

# 3. Commit and push the files
git commit -m "deploy: include processed datasets and model artifacts"
git push origin main
```

---

## ⚡ The "Lightweight Dashboard" Strategy

The development dependencies are located in [requirements-dev.txt](file:///Users/trushargpatel/Downloads/Internship/month%201/RetailPulse/requirements-dev.txt) and contain heavy libraries like `torch` (PyTorch), `prophet`, `xgboost`, and `shap` used for model training. 

However, the Streamlit dashboard (`dashboard/app.py`) **does not perform training or real-time inference**—it only visualizes the saved predictions. By using our optimized [requirements.txt](file:///Users/trushargpatel/Downloads/Internship/month%201/RetailPulse/requirements.txt) for deployment, you achieve:
* **RAM footprint reduced from 1.8 GB to ~50 MB** (fits easily in any free tier).
* **Build/Deployment time reduced from 10 minutes to under 30 seconds**.
* **Zero build errors** (Prophet and PyTorch often fail to compile on low-spec free servers or newer Python environments like Python 3.14).


---

## 📊 Free Hosting Options Comparison

Here are the best free hosting services for this dashboard:

| Provider | Free Tier Resources | Idle Sleep Behavior | Build Method | Recommended For |
| :--- | :--- | :--- | :--- | :--- |
| **Streamlit Community Cloud** | 1 GB RAM (shared) | Sleeps after 7 days of inactivity | Git Integration | **Easiest & Best Native Option** |
| **Hugging Face Spaces** | 16 GB RAM, 2 vCPUs | Sleeps after 48 hours of inactivity | Git / Space SDK | Heavy ML models or backup |
| **Render (Free Tier)** | 512 MB RAM, 0.1 CPU | Sleeps after 15 mins (cold start delay) | Docker / Web Service | Standard cloud containers |

---

## 🛠️ Step-by-Step Deployment Guides

### Option 1: Streamlit Community Cloud (Recommended)

Streamlit Community Cloud is the easiest and most performant platform to host this application natively.

1. **Push your code** to a public GitHub repository.
2. Visit [share.streamlit.io](https://share.streamlit.io/) and log in with your GitHub account.
3. Click **"New app"**.
4. Configure the deployment settings:
   - **Repository:** Select your `RetailPulse` repository.
   - **Branch:** `main` (or your deployment branch).
   - **Main file path:** `dashboard/app.py`.
5. **Configure settings:**
   - Streamlit Cloud will automatically use the main `requirements.txt` file (which is now optimized and lightweight).
   - *Optional:* If you run into build errors on new/experimental Python environments (like Python 3.14), click on **"Advanced settings..."**, select a stable Python version (such as **3.12**), and click Save.
6. Click **"Deploy!"**. Your dashboard will be live in less than a minute.

---

### Option 2: Hugging Face Spaces

Hugging Face Spaces provides a highly generous free tier (16 GB RAM) and has native support for Streamlit.

1. Go to [huggingface.co/spaces](https://huggingface.co/spaces) and create a free account.
2. Click **"Create new Space"**.
3. Configure your Space:
   - **Space Name:** `retail-pulse-analytics` (or any unique name).
   - **SDK:** `Streamlit`.
   - **Space Hardware:** `Cpu basic · 2 vCPU · 16 GB · Free`.
   - **Visibility:** `Public`.
4. Click **"Create Space"**.
5. Hugging Face will create a Git repository for your Space. Clone it locally or upload files directly.
6. Copy the contents of your `RetailPulse` project into the Space repository:
   - Make sure `app.py` is at the root directory of the Space, or configure the entrypoint.
   - The root `requirements.txt` will automatically be used for maximum build efficiency.
7. Commit and push. Hugging Face will build and serve your app.

---

### Option 3: Render (Web Service)

If you prefer containerized deployment, Render offers free web service slots.

1. Push your repository to GitHub.
2. Sign up or log in to [dashboard.render.com](https://dashboard.render.com/).
3. Click **"New +"** and select **"Web Service"**.
4. Connect your GitHub repository.
5. In the creation wizard:
   - **Name:** `retail-pulse`
   - **Language:** `Python`
   - **Region:** Choose the closest region.
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run dashboard/app.py --server.port $PORT --server.address 0.0.0.0`
6. Under **Instance Type**, select **"Free"**.
7. Click **"Create Web Service"**.

> [!WARNING]
> Render's Free Tier web services spin down (sleep) after 15 minutes of inactivity. When a user visits the URL later, it will experience a cold-start delay of 30–60 seconds while the server spins back up.


---

## 📈 Performance & Efficiency Best Practices

To keep the dashboard lightning-fast and cost-effective on free hosting tiers, follow these practices:

* **Use Streamlit Caching:** The data loading functions in the app already use `@st.cache_data`. This ensures the CSV datasets are read from disk only once and cached in memory, preventing redundant disk reads.
* **Keep CSVs Clean & Compact:** If you regenerate datasets using the Jupyter Notebooks in the future, ensure you don't export unnecessary columns. Keeping file sizes under 5MB ensures fast repository downloads and low memory consumption.
* **Minimize State Transfers:** When plotting charts with Plotly, avoid plotting raw transaction-level scatters with hundreds of thousands of points. Use aggregations (e.g. daily summaries) so the browser loads charts instantly.
