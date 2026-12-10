# Cardiovascular XAI — Technical Quick Reference

**Project:** Cardiovascular Disease Risk Prediction with Explainable AI  
**Architecture:** Streamlit + Node.js/Express + FastAPI + PostgreSQL

## 1. System Architecture

| Component | Technology | Port | Responsibility |
|---|---|---:|---|
| Frontend | Python / Streamlit | 8501 | User interface |
| Backend | Node.js / Express | 3000 | Authentication, API and business logic |
| ML API | Python / FastAPI | 8000 | Model inference |
| Database | PostgreSQL | — | Persistent application data |
| ORM | Prisma | — | Database access |

### Prediction request flow

1. User enters patient parameters in Streamlit.
2. Streamlit sends JSON data to Express.
3. Express validates the JWT and identifies the user.
4. Express forwards input data to FastAPI.
5. FastAPI calculates derived features and runs the trained ML model.
6. FastAPI returns the prediction result.
7. Express stores the prediction and input data using Prisma.
8. Express returns the result to Streamlit.
9. Streamlit displays the prediction.

**Important:** Streamlit should not load the `.pkl` model or communicate directly with PostgreSQL. Model inference belongs to FastAPI; persistence belongs to Express.

## 2. Starting the Application

All three services must run simultaneously in separate terminals.

### Terminal 1 — Express Backend

```bash
cd ~/Study_material/Disease_Detection/backend
npm run dev
```

Expected address: `http://127.0.0.1:3000`

### Terminal 2 — FastAPI ML Service

```bash
cd ~/Study_material/Disease_Detection/ml/cardiovascular-xai

source .venv/bin/activate

uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Useful URLs:
- Health check: `http://127.0.0.1:8000/health`
- API documentation: `http://127.0.0.1:8000/docs`

### Terminal 3 — Streamlit Frontend

```bash
cd ~/Study_material/Disease_Detection/ml/cardiovascular-xai/frontend

source ../.venv/bin/activate

streamlit run app.py
```

Expected address: `http://localhost:8501`

## 3. Important Backend API Endpoints

Base URL: `http://127.0.0.1:3000/api`

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Register user |
| POST | `/auth/login` | Authenticate user |
| GET | `/users/profile` | Retrieve profile |
| PATCH | `/users/profile` | Update profile |
| DELETE | `/users/account` | Delete account |
| POST | `/predictions` | Submit prediction |
| GET | `/predictions/history` | Retrieve prediction history |
| GET | `/predictions/:id` | Retrieve prediction details |

Protected endpoints require:

```http
Authorization: Bearer <JWT_TOKEN>
```

## 4. Important Project Files

| File | Responsibility |
|---|---|
| `frontend/app.py` | Streamlit navigation and pages |
| `frontend/prediction.py` | Prediction form and result display |
| `frontend/api_client.py` | Centralized HTTP communication with Express |
| `api/main.py` | FastAPI inference endpoints |
| `ml/models/heart_model.pkl` | Serialized trained ML model |
| `ml/data/heart_cleaned.csv` | Processed dataset |
| `backend/src/app.js` | Express application configuration |
| `backend/src/server.js` | Backend server startup |
| `backend/src/middleware/authenticate.js` | JWT verification |
| `backend/src/modules/prediction/` | Prediction controller and service |
| `backend/src/database/prisma.js` | Prisma database connection |

## 5. Common Troubleshooting

| Error | Likely cause | Solution |
|---|---|---|
| Connection refused on port 3000 | Express not running | Start `npm run dev` |
| ML service unavailable | FastAPI not running | Start Uvicorn |
| HTTP 500 | Backend processing failure | Inspect Express terminal |
| Empty prediction history | Wrong authenticated user or no saved records | Check JWT user ID and Prisma |
| Invalid token | Expired or incorrect JWT | Log in again |
| Model loading warning | scikit-learn version mismatch | Recreate compatible ML environment or retrain model |

### Model version warning

The current model was serialized using scikit-learn 1.6.1, while the active environment reports 1.9.1.

This can cause compatibility issues. Ideally, use the original compatible version or retrain and serialize the model using the intended production environment.

## 6. Current Development Status

**Completed / working:**
- ML model training and serialization.
- FastAPI inference service.
- Express backend and API routing.
- User registration and authentication.
- JWT authorization.
- PostgreSQL and Prisma integration.
- Prediction submission and result display.
- Prediction persistence and history.
- Dataset page.

**Remaining:**
1. Verify prediction ownership and persistence.
2. Integrate SHAP and LIME explainability.
3. Implement model comparison using actual evaluation metrics.
4. Improve dashboard statistics.
5. Complete application testing.
6. Refine UI and prepare documentation.

## 7. Important Development Principles

- Keep ML inference separate from backend business logic.
- Never expose JWT secrets or database credentials in GitHub.
- Never trust a user ID supplied by the frontend; derive it from the authenticated JWT.
- Validate incoming API requests.
- Store prediction inputs and results consistently.
- Keep API contracts consistent between Streamlit, Express and FastAPI.
- Treat predictions as educational research estimates, not medical diagnoses.

---

**Quick startup reminder:** Backend → FastAPI → Streamlit.

**Project architecture:** Streamlit handles presentation, Express handles application logic and persistence, FastAPI handles machine learning, and PostgreSQL stores application data.