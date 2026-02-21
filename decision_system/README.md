# Decision Control System (ML-Based)

An end-to-end Machine Learning–powered Decision Control System that evaluates requests, predicts risk levels, applies rule-based overrides, and supports human-in-the-loop decision making.

This system combines ML predictions with business logic to ensure safe, reliable, and auditable automated decisions.

---

## Features

- Risk prediction using trained ML model
- Confidence-based decision zones (approve / reject / review)
- Rule-based override engine
- Human-in-the-Loop escalation mechanism
- Decision logging for audit and traceability
- REST API built with FastAPI
- MySQL database integration

---

## How It Works

1. User submits request data
2. ML model predicts approval probability / risk score
3. Confidence thresholds classify decision
4. Business rules may override ML output
5. System either:
   - Auto-approves
   - Auto-rejects
   - Escalates for manual review
6. All decisions are stored for monitoring and auditing

---

## Tech Stack

- Python
- FastAPI
- Scikit-learn
- MySQL
- Pandas & NumPy
- Uvicorn
