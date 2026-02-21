import mysql.connector
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = conn.cursor(dictionary=True)

query = """
SELECT 
    d.decision_id,
    d.transaction_id,
    d.ml_prediction,
    d.ml_confidence,
    d.confidence_zone,
    t.transaction_amount
FROM decision_logs d
JOIN transaction_events t
ON d.transaction_id = t.transaction_id
WHERE d.final_decision IS NULL
"""

cursor.execute(query)
records = cursor.fetchall()

def is_high_risk(amount):
    return amount > 50000

for row in records:
    decision_id = row["decision_id"]
    ml_pred = row["ml_prediction"]
    zone = row["confidence_zone"]
    amount = row["transaction_amount"]

    final_decision = None
    escalate = False

    # RULE 1: Low confidence → auto reject
    if zone == "LOW_CONFIDENCE":
        final_decision = "REJECT"

    # RULE 2: Medium confidence → human review
    elif zone == "MEDIUM_CONFIDENCE":
        final_decision = "PENDING_REVIEW"
        escalate = True

    # RULE 3: ML allows but transaction is risky
    elif ml_pred == "ALLOW" and is_high_risk(amount):
        final_decision = "REJECT"

    # RULE 4: Otherwise trust ML
    else:
        final_decision = ml_pred

    # Update decision_logs
    cursor.execute("""
        UPDATE decision_logs
        SET final_decision = %s,
            decision_time = %s
        WHERE decision_id = %s
    """, (final_decision, datetime.now(), decision_id))

    # Insert into human review table if needed
    if escalate:
        cursor.execute("""
            INSERT INTO human_review_flags
            (decision_id, review_status, reviewed_time)
            VALUES (%s, %s, %s)
        """, (decision_id, "PENDING", datetime.now()))

conn.commit()
conn.close()
print("Decision Control Engine executed successfully.")
