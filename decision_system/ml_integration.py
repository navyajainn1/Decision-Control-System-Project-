#Load datasets

import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
import joblib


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

# Load tables into DataFrames
df_transaction_events = pd.read_sql("SELECT * FROM transaction_events", conn)
df_decision_logs = pd.read_sql("SELECT * FROM decision_logs", conn)
df_human_review_flags = pd.read_sql("SELECT * FROM human_review_flags", conn)

conn.close()

# print(df_transaction_events.head())
# print(df_decision_logs.head())
# print(df_human_review_flags.head())
    

# Risk features

df_transaction_events["amount_risk"] = df_transaction_events["transaction_amount"].apply(
    lambda x: "HIGH" if x > 50000 else "LOW"
)


freq_df = (
    df_transaction_events
    .groupby("user_id")
    .size()
    .reset_index(name="txn_count_24h")
)

df_transaction_events = df_transaction_events.merge(
    freq_df,
    on="user_id",
    how="left"
)

df_transaction_events["frequency_risk"] = df_transaction_events["txn_count_24h"].apply(
    lambda x: "HIGH" if x > 3 else "LOW"
)

reliability_df = (
    df_transaction_events
    .groupby("user_id")["status"]
    .apply(lambda x: (x == "SUCCESS").mean())
    .reset_index(name="reliability_score")
)

df_transaction_events = df_transaction_events.merge(
    reliability_df,
    on="user_id",
    how="left"
)

# print(df_transaction_events.dtypes)

df_txh = df_transaction_events.copy()

df_txh = df_txh.drop(columns=['event_time','transaction_id','user_id'])

from sklearn.preprocessing import LabelEncoder
lb_amt = LabelEncoder()
lb_status = LabelEncoder()
lb_freq = LabelEncoder()

df_txh['amount_risk'] = lb_amt.fit_transform(df_txh['amount_risk'])
df_txh['status'] = lb_status.fit_transform(df_txh['status'])
df_txh['frequency_risk'] = lb_freq.fit_transform(df_txh['frequency_risk'])

x = df_txh.drop(columns=['status'])
y = df_txh['status']

from sklearn.model_selection import train_test_split

x_train,x_test,y_train,y_test = train_test_split(x,y,test_size=0.2,random_state=42)

from sklearn.preprocessing import StandardScaler
sc = StandardScaler()
x_train_sc = sc.fit_transform(x_train)
x_test_sc = sc.transform(x_test)

from sklearn.linear_model import LogisticRegression

lr = LogisticRegression()
lr.fit(x_train_sc,y_train)

y_pred_prob = lr.predict_proba(x_test_sc)[:, 1]
y_pred = lr.predict(x_test_sc)

# Save trained model & scaler
joblib.dump(lr, "risk_model.pkl")
joblib.dump(sc, "risk_scaler.pkl")

print("Model and scaler saved successfully.")


from sklearn.metrics import accuracy_score,classification_report,roc_auc_score

# Evaluate
print("accuracy_score: ",accuracy_score(y_test,y_pred))
print(classification_report(y_test, y_pred))
print("ROC AUC:", roc_auc_score(y_test, y_pred_prob))


df_predictions = pd.DataFrame({
    'transaction_id': df_transaction_events.loc[x_test.index, 'transaction_id'],
    'ml_prediction': ['REJECT' if p > 0.5 else 'ALLOW' for p in y_pred_prob],
    'ml_confidence': y_pred_prob
})

# Confidence zone mapping
def get_confidence_zone(prob):
    if prob >= 0.80:
        return "HIGH_CONFIDENCE"
    elif prob >= 0.55:
        return "MEDIUM_CONFIDENCE"
    else:
        return "LOW_CONFIDENCE"

df_predictions['confidence_zone'] = df_predictions['ml_confidence'].apply(get_confidence_zone)

df_predictions.reset_index(drop=True, inplace=True)
print(df_predictions.head())

df_predictions.to_csv(
    "ml_predictions_output.csv",
    index=False
)

print("ML predictions saved to ml_predictions_output.csv")

