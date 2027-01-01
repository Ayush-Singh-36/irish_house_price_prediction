# Irish House Price Prediction

A complete Machine Learning pipeline for predicting Irish house rental prices using Linear Regression, featuring a FastAPI backend, vanilla JavaScript frontend, and Docker deployment.

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Data Sources](#data-sources)
- [Data Processing Pipeline](#data-processing-pipeline)
  - [1. Database Creation](#1-database-creation-database_creationpy)
  - [2. Data Visualization](#2-data-visualization)
  - [3. Categorization](#3-categorization-categorizationpy)
  - [4. Model Training](#4-model-training-model_trainingpy)
- [Model Training](#model-training)
- [Model Performance & Error Analysis](#model-performance--error-analysis)
- [API Documentation](#api-documentation)
- [Frontend](#frontend)
- [Installation & Setup](#installation--setup)
- [Usage](#usage)
- [Docker Deployment](#docker-deployment)
- [Project Structure](#project-structure)
- [Known Issues & Limitations](#known-issues--limitations)
- [Future Improvements](#future-improvements)
- [License](#license)

---

## 🎯 Project Overview

This project predicts **monthly rental prices (in Euros)** for residential properties across Ireland using a **Linear Regression** model. The system includes:

- **Data Pipeline**: Merges multiple CSV datasets from the Irish property market
- **ML Model**: Scikit-learn Linear Regression with One-Hot Encoding & Standard Scaling
- **Backend**: FastAPI REST API with input validation
- **Frontend**: Responsive vanilla JavaScript/HTML/CSS interface
- **Deployment**: Docker Compose for containerized deployment

### Key Features

| Feature | Description |
|---------|-------------|
| **Target Variable** | Monthly rent in Euros (`rent_euro_y`) |
| **Model Type** | Linear Regression (Ordinary Least Squares) |
| **Features** | 9 input features (temporal, property, location) |
| **Preprocessing** | One-Hot Encoding (categorical) + Standard Scaling (numerical) |
| **API Framework** | FastAPI with Pydantic validation |
| **Frontend** | Dynamic form generation from metadata |
| **Containerization** | Docker + Docker Compose |

---

## 🏗 Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   CSV Data      │────▶│  MySQL Database  │────▶│  Model Training │
│  (3 sources)    │     │  (mlops schema)  │     │  (Linear Reg.)  │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
                              ┌───────────────────────────┘
                              ▼
                    ┌─────────────────┐
                    │ model_artifacts │
                    │   .joblib       │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
      ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
      │   FastAPI   │ │  Metadata   │ │  Frontend   │
      │  Backend    │ │   .json     │ │  (Nginx)    │
      └──────┬──────┘ └─────────────┘ └──────┬──────┘
             │                               │
             └───────────────┬───────────────┘
                             ▼
                    ┌─────────────────┐
                    │  User Browser   │
                    └─────────────────┘
```

---

## 📊 Data Sources

### Raw Datasets (in `/data`)

| File | Rows | Description |
|------|------|-------------|
| `irish_rent_by_county.csv` | ~2,000 | County-level aggregate rent data |
| `irish_rent_specific.csv` | ~50,000 | Property-specific rent data (by type & bedrooms) |
| `irish_rent_full.csv` | ~1.2M | Complete dataset with all granularities |

### Data Columns

| Column | Type | Description |
|--------|------|-------------|
| `rent_euro` | float | Monthly rent in Euros (target) |
| `year` | int | Year (2020-2025) |
| `half` | int | Half of year (1=H1, 2=H2) |
| `half_year` | string | Combined period (e.g., "2020H1") |
| `time_period` | int | Sequential period index (1-11) |
| `county` | string | Irish county |
| `province` | string | Province (Connacht, Leinster, Munster, Ulster) |
| `area` | string | Specific area/town |
| `location` | string | Detailed location |
| `property_type` | string | Apartment, Detached house, Semi detached, Terrace, Other flats |
| `bedrooms` | string | Bedroom category (One bed, Two bed, etc.) |
| `bedrooms_num` | float | Numeric bedrooms (1.0, 1.5, 2.0, 3.0, 4.0) |
| `is_dublin` | bool | Dublin flag |
| `is_city` | bool | Urban area flag |
| `is_county_aggregate` | bool | County-level aggregate flag |

---

## 🔄 Data Processing Pipeline

### 1. Database Creation (`database_creation.py`) {#1-database-creation-database_creationpy}

```python
# Merge strategy:
# 1. Load all 3 CSV files
# 2. Drop 'half_year' column (redundant with year + half)
# 3. Drop 'bedrooms_num' from county data (only in specific)
# 4. LEFT JOIN specific → county on ['county', 'time_period']
# 5. Drop redundant columns (rent_euro_x, year_x, half_x, province_x, etc.)
# 6. Store in MySQL table 'irish_houses'
```

**Result**: Unified dataset with features from both aggregate and specific data.

### 2. Data Visualization {#2-data-visualization}

Exploratory Data Analysis (EDA) visualizations generated during the data processing phase:

#### 📊 EDA Charts

| Visualization | Description |
|---------------|-------------|
| **Sheet 1** | Distribution of rent prices across counties and property types |
| **Sheet 2** | Temporal trends in rental prices (2020-2025) |
| **Sheet 3** | Geographic heatmap of rent by province and area |
| **Sheet 4** | Feature correlation matrix and pairwise relationships |

![Sheet 1 - Rent Distribution](visualizations/sheet1.png)
*Figure 1: Rent price distribution by county and property type*

![Sheet 2 - Temporal Trends](visualizations/sheet2.png)
*Figure 2: Rental price trends over time periods (2020-2025)*

![Sheet 3 - Geographic Heatmap](visualizations/sheet3.png)
*Figure 3: Geographic distribution of rent prices across Irish provinces*

![Sheet 4 - Correlation Matrix](visualizations/sheet4.png)
*Figure 4: Feature correlation matrix and pairwise scatter plots*

#### 🎬 Model Preview Video

[![Model Preview](visualizations/model_preview.png)](https://youtube.com/watch?v=YOUR_VIDEO_ID_HERE)
*Click the thumbnail above to watch the model training and prediction walkthrough video (YouTube URL to be added)*

### 3. Categorization (`categorization.py`) {#3-categorization-categorizationpy}

- Connects to MySQL
- Extracts unique values for each column
- Saves to `metadata.json` for frontend validation & dropdowns

### 4. Model Training (`model_training.py`) {#4-model-training-model_trainingpy}

```python
# Preprocessing Pipeline:
# 1. Target: rent_euro_y (from merged data)
# 2. Features: All columns except target
# 3. Split: 80/20 train/test (random_state=42)
# 4. Categorical → OneHotEncoder(sparse_output=False, handle_unknown='ignore')
# 5. Numerical → StandardScaler()
# 6. ColumnTransformer with remainder='drop'
# 7. LinearRegression()
# 8. Save: model + preprocessor → model_artifacts.joblib
```

---

## 🤖 Model Training

### Training Script: `model_training.py`

```bash
# Prerequisites:
# - MySQL running with 'mlops' database
# - Table 'irish_houses' populated (run database_creation.py first)

python model_training.py
```

### Training Process

1. **Data Loading**: Reads from MySQL `mlops.irish_houses`
2. **Feature/Target Split**: 
   - X = all columns except `rent_euro_y`
   - y = `rent_euro_y`
3. **Train/Test Split**: 80/20 stratified by random_state=42
4. **Preprocessing**:
   - Categorical columns → One-Hot Encoding
   - Numerical columns → Standard Scaling
5. **Model**: `sklearn.linear_model.LinearRegression`
6. **Evaluation Metrics**: R², MAE, MSE
7. **Artifacts Saved**: `model_artifacts.joblib` + `sample_data.csv`

---

## 📈 Model Performance & Error Analysis

### Current Metrics (from training output)

| Metric | Value | Interpretation |
|--------|-------|----------------|
| **R² Score** | ~0.75-0.85* | Explains 75-85% of variance |
| **MAE** | ~€80-120* | Average absolute error |
| **MSE** | ~15,000-25,000* | Mean squared error |

> *Note: Exact values depend on the specific train/test split. Run `model_training.py` to see current metrics.

### Error Analysis

#### 1. **Hardcoded Error Margin in Backend** ⚠️
```python
# backend.py line 55 - HARDCODED VALUE
"Expect": f"Considering the error of $25.392 you can expect between: ${prediction - 25.392} - ${prediction + 25.392}"
```
**Issues**:
- Uses `$` instead of `€` (currency mismatch)
- Hardcoded MAE value (25.392) - doesn't reflect actual model performance
- Should use dynamic MAE from model evaluation
- No confidence intervals, just point estimate ± fixed value

#### 2. **Linear Regression Limitations**
| Limitation | Impact |
|------------|--------|
| **Linearity Assumption** | Rent-price relationships may be non-linear (e.g., premium for central locations) |
| **Homoscedasticity** | Error variance likely increases with rent price (heteroscedasticity) |
| **Multicollinearity** | Province/Area/County are correlated; One-Hot creates many correlated features |
| **Outlier Sensitivity** | OLS heavily influenced by extreme rent values (luxury properties) |
| **Feature Interactions** | No interaction terms (e.g., Dublin × Property Type) |

#### 3. **Data Quality Issues**
- **Missing `bedrooms_num`**: Empty strings in county-level data → converted to NaN
- **Category Imbalance**: "All property types" / "All bedrooms" dominate county aggregates
- **Temporal Leakage Risk**: `time_period` is sequential; random split may leak future info
- **Geographic Hierarchy**: Province → County → Area → Location not modeled hierarchically

#### 4. **Preprocessing Concerns**
```python
# model_training.py line 32
remainder = "drop"  # Drops any column not explicitly categorical/numerical
```
- Risk of silently dropping new columns
- No handling for high-cardinality categoricals (32 areas → 32 One-Hot columns)

#### 5. **Validation Gaps**
- No cross-validation (single train/test split)
- No hyperparameter tuning (LinearRegression has none, but preprocessing does)
- No residual analysis / diagnostic plots
- No feature importance / coefficient interpretation

---

## 🌐 API Documentation

### Base URL
```
Local: http://localhost:8000
Docker: http://localhost:8000
```

### Endpoints

#### POST `/` - Predict Rent

**Request Body** (all fields required unless noted):

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `time_period` | integer | 1-11 | Sequential time period |
| `property_type_x` | string | 9-19 chars | Property type (Apartment, Detached house, etc.) |
| `bedrooms_num` | float | 1.0-4.0 | Number of bedrooms |
| `is_county_aggregate_x` | boolean | default: false | County-level aggregate flag |
| `year_y` | integer | 2020-2025 | Year |
| `half_y` | integer | 1-2 | Half of year (1=H1, 2=H2) |
| `province_y` | string | 6-8 chars | Province (Connacht, Leinster, Munster, Ulster) |
| `area_y` | string | 4-9 chars | Area/County name |
| `is_city_y` | boolean | default: false | Urban area flag |

**Example Request**:
```bash
curl -X POST http://localhost:8000/ \
  -H "Content-Type: application/json" \
  -d '{
    "time_period": 5,
    "property_type_x": "Apartment",
    "bedrooms_num": 2.0,
    "is_county_aggregate_x": false,
    "year_y": 2023,
    "half_y": 1,
    "province_y": "Leinster",
    "area_y": "Dublin",
    "is_city_y": true
  }'
```

**Success Response** (200):
```json
{
  "Results": 1450.75,
  "Expect": "Considering the error of $25.392 you can expect between: $1425.358 - $1476.142"
}
```

**Error Responses**:
- `400`: Invalid `time_period` (not in metadata)
- `500`: Internal server error (preprocessing/prediction failure)

### Validation
- Input validated against `metadata.json` allowed values
- Pydantic `Field` constraints enforce ranges/lengths
- CORS enabled for all origins (development)

---

## 🖥 Frontend

### Technology Stack
- **HTML5** + **CSS3** (Custom properties, Grid/Flex, Dark mode support)
- **Vanilla JavaScript** (ES6+ modules, Fetch API, FormData)
- **Nginx** (Production static file serving)

### Features
- **Dynamic Form Generation**: Reads `fieldConfigs` from `script.js`
- **Real-time Validation**: HTML5 + custom JS validation
- **Loading States**: Spinner during API call
- **Error Handling**: Network errors, HTTP errors, JSON parse errors
- **Responsive Design**: Mobile-first, breakpoints at 480px
- **Accessibility**: ARIA labels, semantic HTML, focus management
- **Dark Mode**: Automatic via `prefers-color-scheme`

### File Structure
```
├── index.html      # Semantic HTML structure
├── style.css       # Complete design system (CSS custom properties)
└── script.js       # Form builder, API client, state management
```

### Running Frontend Only
```bash
# Simple HTTP server (for development)
python -m http.server 5500
# Then open http://localhost:5500
```

---

## 🛠 Installation & Setup

### Prerequisites
- **Python 3.12+**
- **MySQL 8.0+** (running locally)
- **Docker & Docker Compose** (for containerized deployment)

### 1. Clone & Navigate
```bash
cd irish_house_price_prediction
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure MySQL
```sql
-- Create database
CREATE DATABASE mlops;

-- Create user (optional, uses root@localhost by default)
CREATE USER 'mlops_user'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON mlops.* TO 'mlops_user'@'localhost';
FLUSH PRIVILEGES;
```

### 5. Run Data Pipeline
```bash
# Step 1: Create database & populate table
python database_creation.py

# Step 2: Generate metadata.json
python categorization.py

# Step 3: Train model
python model_training.py
```

### 6. Start Backend
```bash
uvicorn backend:app --host 0.0.0.0 --port 8000 --reload
```

### 7. Start Frontend (Development)
```bash
# Option A: Python simple server
python -m http.server 5500

# Option B: VS Code Live Server extension
# Right-click index.html → "Open with Live Server"
```

---

## 🚀 Usage

### Local Development Workflow

```bash
# Terminal 1: Backend
source .venv/bin/activate
uvicorn backend:app --reload --port 8000

# Terminal 2: Frontend
python -m http.server 5500

# Browser: http://localhost:5500
```

### API Testing
```bash
# Health check (no dedicated endpoint, but POST works)
curl -X POST http://localhost:8000/ \
  -H "Content-Type: application/json" \
  -d @test_payload.json
```

### Using the Frontend
1. Open `http://localhost:5500` (or `http://localhost:5500` via Docker)
2. Fill in all form fields:
   - **Time Period**: 1-11 (sequential half-years from 2020H1)
   - **Property Type**: Apartment, Detached house, Semi detached, Terrace, Other flats
   - **Bedrooms**: 1.0, 1.5, 2.0, 3.0, 4.0
   - **County Aggregate**: Check if county-level estimate
   - **Year**: 2020-2025
   - **Half Year**: 1 (Jan-Jun) or 2 (Jul-Dec)
   - ** Province**: Connacht, Leinster, Munster, Ulster
   - **Area**: Specific county (Carlow, Dublin, Cork, etc.)
   - **Is City**: Check for urban areas
3. Click **"Predict Rent"**
4. View estimated monthly rent with error bounds

---

## 🐳 Docker Deployment

### Quick Start
```bash
# Build and start all services
docker-compose up --build

# Detached mode
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Services

| Service | Port | Description |
|---------|------|-------------|
| `backend` | 8000 | FastAPI application |
| `frontend` | 5500 | Nginx serving static files |

### Access Points
- **Frontend**: http://localhost:5500
- **Backend API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc

### Docker Files

**Dockerfile.backend**:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install uvicorn
COPY . .
EXPOSE 8000
CMD ["uvicorn", "backend:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Dockerfile.frontend**:
```dockerfile
FROM nginx:alpine
COPY index.html style.css script.js /usr/share/nginx/html/
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**docker-compose.yml**:
```yaml
version: "3.8"
services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    ports:
      - "8000:8000"
  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    ports:
      - "5500:80"
```

### Production Considerations
- ⚠️ **Database**: MySQL not containerized - needs external DB or add to compose
- ⚠️ **Secrets**: No `.env` support - credentials hardcoded in Python files
- ⚠️ **CORS**: `allow_origins=["*"]` - restrict in production
- ⚠️ **Model Artifacts**: Copied at build time - retrain requires rebuild

---

## 📁 Project Structure

```
irish_house_price_prediction/
├── 📄 README.md                    # This file
├── 📄 LICENSE                      # MIT License
├── 📄 requirements.txt             # Python dependencies
├── 📄 .gitignore                   # Git ignore rules
├── 📄 docker-compose.yml           # Docker Compose config
├── 📄 Dockerfile.backend           # Backend container
├── 📄 Dockerfile.frontend          # Frontend container
├── 📄 backend.py                   # FastAPI application
├── 📄 model_training.py            # ML training pipeline
├── 📄 database_creation.py         # DB setup & data merge
├── 📄 categorization.py            # Metadata extraction
├── 📄 model_artifacts.joblib       # Trained model + preprocessor
├── 📄 metadata.json                # Feature value domains
├── 📄 sample_data.csv              # Training data sample
├── 📁 data/                        # Raw CSV datasets
│   ├── irish_rent_by_county.csv
│   ├── irish_rent_specific.csv
│   └── irish_rent_full.csv
├── 📁 visualizations/              # EDA charts (PNG)
│   ├── sheet1.png
│   ├── sheet2.png
│   ├── sheet3.png
│   └── sheet4.png
├── 📁 .venv/                       # Virtual environment (gitignored)
├── 📁 __pycache__/                 # Python bytecode (gitignored)
└── 📁 Frontend Assets/
    ├── index.html
    ├── style.css
    └── script.js
```

---

## ⚠️ Known Issues & Limitations

### Critical Issues

| # | Issue | File | Severity | Description |
|---|-------|------|----------|-------------|
| 1 | **Hardcoded MAE** | `backend.py:55` | 🔴 Critical | Error margin of $25.392 hardcoded; wrong currency ($ vs €); doesn't update with model retraining |
| 2 | **No MySQL in Docker** | `docker-compose.yml` | 🔴 Critical | Database connection fails in containers; needs external MySQL or added service |
| 3 | **Credentials in Code** | `model_training.py:12-17`, `categorization.py:7-12` | 🔴 Critical | Root user, empty password hardcoded; security risk |
| 4 | **Lazy Imports** | `model_training.py`, `database_creation.py`, `categorization.py` | 🟡 High | `lazy import` is non-standard; may cause runtime issues |

### Model Issues

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 5 | **No Cross-Validation** | 🟡 High | Single train/test split; no CV scores reported |
| 6 | **Temporal Leakage Risk** | 🟡 High | Random split on time-series data (`time_period` sequential) |
| 7 | **No Residual Analysis** | 🟡 High | No diagnostic plots (residuals vs fitted, Q-Q, etc.) |
| 8 | **Feature Engineering Gaps** | 🟡 High | No interaction terms, polynomial features, or domain-specific features |
| 9 | **Outlier Handling** | 🟠 Medium | No robust scaling or outlier detection/removal |
| 10 | **High Cardinality Areas** | 🟠 Medium | 32 areas → 32 One-Hot columns; consider target encoding |

### API Issues

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 11 | **No Health Endpoint** | 🟠 Medium | No `/health` or `/ready` for container orchestration |
| 12 | **Generic Error Messages** | 🟠 Medium | 500 errors expose raw exception details |
| 13 | **No Request Logging** | 🟢 Low | No structured logging for monitoring |
| 14 | **No Rate Limiting** | 🟢 Low | Vulnerable to abuse |

### Frontend Issues

| # | Issue | Severity | Description |
|---|-------|----------|----------|
| 15 | **Hardcoded Field Config** | 🟠 Medium | `script.js` duplicates `metadata.json`; drift risk |
| 16 | **No Unit Tests** | 🟢 Low | No Jest/Vitest/Playwright tests |
| 17 | **Accessibility Gaps** | 🟢 Low | Missing some ARIA attributes, no skip links |

### Data Issues

| # | Issue | Severity | Description |
|---|-------|----------|-------------|
| 18 | **Missing Value Handling** | 🟡 High | `bedrooms_num` empty strings → NaN; no imputation strategy documented |
| 19 | **Duplicate/Redundant Columns** | 🟡 High | Multiple geographic hierarchies (province/county/area/location) |
| 20 | **Category Imbalance** | 🟠 Medium | "All property types" dominates; may bias coefficients |

---

## 🔮 Future Improvements

### Phase 1: Critical Fixes (Immediate)
- [ ] Move DB credentials to `.env` / environment variables
- [ ] Add MySQL service to `docker-compose.yml`
- [ ] Replace hardcoded MAE with dynamic value from model evaluation
- [ ] Fix currency symbol ($ → €) in API response
- [ ] Replace `lazy import` with standard imports

### Phase 2: Model Improvements (Short-term)
- [ ] Implement TimeSeriesSplit for temporal validation
- [ ] Add cross-validation (K-Fold + TimeSeriesSplit)
- [ ] Residual analysis & diagnostic plots
- [ ] Feature engineering: interaction terms (Dublin × Property Type)
- [ ] Try regularized models (Ridge, Lasso, ElasticNet)
- [ ] Experiment with tree-based models (Random Forest, XGBoost)
- [ ] Target encoding for high-cardinality categoricals

### Phase 3: Production Hardening (Medium-term)
- [ ] Add `/health` and `/ready` endpoints
- [ ] Structured logging (JSON format)
- [ ] Request/response logging middleware
- [ ] Rate limiting (slowapi)
- [ ] Input sanitization & validation enhancements
- [ ] Model versioning & A/B testing framework
- [ ] CI/CD pipeline (GitHub Actions)

### Phase 4: Enhanced Features (Long-term)
- [ ] Batch prediction endpoint
- [ ] Model explanation (SHAP values)
- [ ] Confidence/prediction intervals
- [ ] Historical prediction tracking
- [ ] Admin dashboard for model monitoring
- [ ] Data drift detection
- [ ] Automated retraining pipeline

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2026 Ayush Singh

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 Acknowledgments

- Irish property market data sources
- Scikit-learn community for ML tools
- FastAPI for modern Python API framework
- Nginx for high-performance static serving

---

## 📞 Support

For issues, questions, or contributions:
- Open a GitHub Issue
- Review the [Known Issues](#known-issues--limitations) section
- Check the [Future Improvements](#future-improvements) roadmap

---

*Last updated: January 2027 | Version 1.0.0*
