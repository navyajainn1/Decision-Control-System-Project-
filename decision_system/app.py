from fastapi import FastAPI, HTTPException
import mysql.connector
import os
from dotenv import load_dotenv
from explanation_engine import generate_explanation
import joblib
import numpy as np

load_dotenv()

app = FastAPI(title="Decision Control System")

# DB CONNECTION
def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

# ML LOAD 
model = joblib.load("risk_model.pkl")   # your trained model
scaler = joblib.load("risk_scaler.pkl") # if used during training



# FLOW-A : EXPLAIN EXISTING DECISION (AUDIT)
@app.post("/decision/evaluate")
def evaluate_decision(payload: dict):

    transaction_id = payload.get("transaction_id")

    if not transaction_id:
        raise HTTPException(status_code=400, detail="transaction_id required")

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        query = """
        SELECT
            d.decision_id,
            d.ml_prediction,
            d.ml_confidence,
            d.confidence_zone,
            d.final_decision,
            t.transaction_amount
        FROM decision_logs d
        JOIN transaction_events t
        ON d.transaction_id = t.transaction_id
        WHERE d.transaction_id = %s
        """

        cursor.execute(query, (transaction_id,))
        row = cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Decision not found")

        explanation = generate_explanation(
            row["ml_prediction"],
            row["ml_confidence"],
            row["confidence_zone"],
            row["transaction_amount"],
            row["final_decision"]
        )

        return {
            "transaction_id": transaction_id,
            "final_decision": row["final_decision"],
            "ml_prediction": row["ml_prediction"],
            "ml_confidence": float(row["ml_confidence"]),
            "confidence_zone": row["confidence_zone"],
            "decision_path": explanation
        }

    finally:
        cursor.close()
        conn.close()

 
# FLOW-B : SCORE NEW TRANSACTION (REAL-TIME)

@app.post("/decision/score")
def score_transaction(payload: dict):

    required_fields = [
        "transaction_amount",
        "txn_count_24h",
        "reliability_score",
        "amount_risk",
        "frequency_risk"
    ]

    for field in required_fields:
        if field not in payload:
            raise HTTPException(
                status_code=400,
                detail=f"Missing field: {field}"
            )

    X = [[
        payload["transaction_amount"],
        payload["txn_count_24h"],
        payload["reliability_score"],
        payload["amount_risk"],
        payload["frequency_risk"]
    ]]

    X_scaled = scaler.transform(X)

    prob = model.predict_proba(X_scaled)[0][1]
    ml_prediction = "REJECT" if prob > 0.5 else "ALLOW"

    return {
        "ml_prediction": ml_prediction,
        "ml_confidence": round(float(prob), 4)
    }
