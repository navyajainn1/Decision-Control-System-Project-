import random
from datetime import datetime, timedelta
import mysql.connector
from dotenv import load_dotenv
import os
import pandas as pd


# Load .env file
load_dotenv()   

# Fetch variables
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Connect to MySQL
conn = mysql.connector.connect(
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD
)

cursor = conn.cursor()

# data generation

NUM_USERS = 200
NUM_TRANSACTIONS = 3000

users = list(range(1000, 1000 + NUM_USERS))
statuses = ["SUCCESS", "FAILED"]

for _ in range(NUM_TRANSACTIONS):
    user_id = random.choice(users)

    # simulate risky vs normal users
    if user_id % 10 == 0:  # risky users
        amount = random.randint(40000, 150000)
        status = random.choices(statuses, weights=[0.6, 0.4])[0]
    else:
        amount = random.randint(500, 30000)
        status = random.choices(statuses, weights=[0.9, 0.1])[0]

    event_time = datetime.now() - timedelta(hours=random.randint(0, 24))

    cursor.execute("""
        INSERT INTO transaction_events
        (user_id, transaction_amount, event_time, status)
        VALUES (%s, %s, %s, %s)
    """, (user_id, amount, event_time, status))


conn.commit()
conn.close()