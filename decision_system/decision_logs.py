import mysql.connector
from dotenv import load_dotenv
import os
from datetime import datetime
import pandas as pd

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = conn.cursor()

df_predictions = pd.read_csv('ml_predictions_output.csv')

insert_query = """
INSERT INTO decision_logs
(transaction_id, ml_prediction, ml_confidence, confidence_zone, decision_time)
VALUES (%s, %s, %s, %s, %s)
"""

for _, row in df_predictions.iterrows():
    cursor.execute(
        insert_query,
        (
            int(row["transaction_id"]),
            row["ml_prediction"],
            float(row["ml_confidence"]),
            row["confidence_zone"],
            datetime.now()
        )
    )

conn.commit()
conn.close()

print('Data inserted successfully in decision_logs')