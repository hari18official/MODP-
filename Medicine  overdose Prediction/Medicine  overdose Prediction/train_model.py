"""
High-Precision Training Pipeline (v6.0)
Uses XGBoost for maximum accuracy on 15k patient records.
Includes problem/symptom encoding.
"""

import pandas as pd
import pickle
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score, f1_score

# ── Load data ──
df = pd.read_csv("synthetic_data.csv")
print(f"Loaded: {df.shape[0]} rows x {df.shape[1]} columns\n")

# ── Encode categoricals ──
le_medicine = LabelEncoder()
df["Medicine_Encoded"] = le_medicine.fit_transform(df["Medicine_Name"])

le_gender = LabelEncoder()
df["Gender_Encoded"] = le_gender.fit_transform(df["Gender"])

le_problem = LabelEncoder()
df["Problem_Encoded"] = le_problem.fit_transform(df["Primary_Problem"])

# Save mappings for UI
ENCODINGS = {
    "medicine": dict(zip(le_medicine.classes_, le_medicine.transform(le_medicine.classes_).astype(int).tolist())),
    "gender": dict(zip(le_gender.classes_, le_gender.transform(le_gender.classes_).astype(int).tolist())),
    "problem": dict(zip(le_problem.classes_, le_problem.transform(le_problem.classes_).astype(int).tolist())),
}

# ── Features & target ──
FEATURES = [
    "Age", "Gender_Encoded", "Weight_kg", "Heart_Rate", "Blood_Pressure",
    "Body_Temperature", "Kidney_Health_Score", "Problem_Encoded", "Medicine_Encoded", "Dosage_mg"
]
X = df[FEATURES]
y = df["Overdose_Risk"]

# ── Split ──
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.15, random_state=42, stratify=y
)

# ── Train XGBoost ──
# ── Train High-Precision XGBoost ──
print("Training Ultra-High Accuracy XGBoost Model (50k records)...")
model = XGBClassifier(
    n_estimators=2000,
    max_depth=10,
    learning_rate=0.03,
    subsample=0.85,
    colsample_bytree=0.85,
    random_state=42,
    use_label_encoder=False,
    eval_metric='logloss'
)
model.fit(X_train, y_train)

# ── Cross-Validation ──
print("\nRunning 5-fold CV to verify stability...")
cv_scores = cross_val_score(model, X_train, y_train, cv=5)
print(f"   CV Mean Accuracy: {cv_scores.mean():.4f}")

# ── Evaluation ──
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"\nFinal Test Accuracy: {acc:.4%}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=["Safe", "Overdose"]))

# ── Save Artifacts ──
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("label_encoder.pkl", "wb") as f:
    pickle.dump(le_medicine, f)

with open("gender_encoder.pkl", "wb") as f:
    pickle.dump(le_gender, f)

with open("problem_encoder.pkl", "wb") as f:
    pickle.dump(le_problem, f)

# Feature display names for charts
display_names = {
    "Age": "Age",
    "Gender_Encoded": "Gender",
    "Weight_kg": "Weight",
    "Heart_Rate": "Heart Rate",
    "Blood_Pressure": "Blood Pressure",
    "Body_Temperature": "Body Temp",
    "Kidney_Health_Score": "Kidney Health",
    "Problem_Encoded": "Primary Problem",
    "Medicine_Encoded": "Medicine Type",
    "Dosage_mg": "Dosage",
}
importances = dict(zip([display_names[f] for f in FEATURES], model.feature_importances_.tolist()))
with open("feature_importances.pkl", "wb") as f:
    pickle.dump(importances, f)

print(f"\nAll artifacts saved. Ready for v6.0 deployment.")
