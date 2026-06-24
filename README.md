
# 🚗 Dynamic Customer Routing System

A production-ready dynamic customer routing system that optimizes daily sales routes using Google OR-Tools and OSRM!

## 🌟 Key Features
- ✅ Load and clean CSV datasets
- ✅ Customer revenue segmentation (High/Medium/Low tiers)
- ✅ K-means clustering for territory assignment
- ✅ Real road distance calculation with OSRM + fast Euclidean fallback
- ✅ Vehicle Routing Problem (VRP) optimization with Google OR-Tools
- ✅ Interactive Folium maps to visualize routes
- ✅ Streamlit dashboard for non-technical users
- ✅ CSV route export for easy download

## 📁 Project Structure
```
dynamic_routes/
├── app.py                 # Streamlit Dashboard
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── run_app.bat            # One-click run script for Windows
├── data/                  # Sample data folder
│   ├── customers.csv      # Sample customers dataset
│   └── salesmen.csv       # Sample salesmen dataset
└── src/                   # Source modules
    ├── __init__.py
    ├── data_cleaning.py      # Data loading/cleaning
    ├── segmentation.py       # Customer revenue segmentation
    ├── clustering.py         # K-means territory assignment
    ├── distance_matrix.py    # Distance matrix (OSRM/Euclidean)
    ├── route_optimizer.py    # OR-Tools VRP solver
    ├── visualization.py      # Folium map visualization
    └── report_generator.py   # Route reporting/CSV export
```

## 🛠️ Local Development
### Requirements
- Python 3.10 or newer
### Installation
1. Clone/download the repo
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```
   **Or (Windows only)**: Double-click `run_app.bat`!

## 🚀 Deploying to Streamlit Cloud
1. Push your code to GitHub
2. Go to https://share.streamlit.io
3. Log in with your GitHub account
4. Click "New App"
5. Fill in the details:
   - Repository: `AviralAwasthi0208/customer-routing-system`
   - Branch: `main`
   - Main file: `app.py`
6. Click "Deploy!" 🎉

### Quick Tip for Large Datasets
Use the **"Use Fast Euclidean Distance"** checkbox in the sidebar for instant results (perfect for 100+ customers)!

## 📊 Sample Data
The `data/` folder contains sample datasets for testing!
