"""
Baseline modeling untuk klasifikasi risk_level gempa Indonesia.

Model dibandingkan: Logistic Regression, Random Forest, XGBoost.
Semua pakai penanganan class imbalance (class_weight / sample_weight)
karena distribusi risk_level sangat timpang (Rendah 76% vs Sangat Tinggi 0.3%).
"""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

DATA_PATH = "data/processed/gempa_features.csv"
RISK_ORDER = ["Rendah", "Sedang", "Tinggi", "Sangat Tinggi"]

NUMERIC_FEATURES = ["lat", "lon", "depth", "mag", "month", "hour"]
CATEGORICAL_FEATURES = ["region"]


def load_data():
    df = pd.read_csv(DATA_PATH)
    df["risk_level"] = pd.Categorical(df["risk_level"], categories=RISK_ORDER, ordered=True)
    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df["risk_level"].astype(str)
    return X, y


def build_preprocessor():
    return ColumnTransformer([
        ("num", StandardScaler(), NUMERIC_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
    ])


def evaluate(name, y_test, y_pred):
    print(f"\n{'=' * 20} {name} {'=' * 20}")
    print(classification_report(y_test, y_pred, labels=RISK_ORDER, digits=3))
    print("Confusion matrix (baris=actual, kolom=predicted), urutan:", RISK_ORDER)
    print(confusion_matrix(y_test, y_pred, labels=RISK_ORDER))
    macro_f1 = f1_score(y_test, y_pred, labels=RISK_ORDER, average="macro")
    print(f"Macro F1: {macro_f1:.3f}")
    return macro_f1


def main():
    X, y = load_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    preprocessor = build_preprocessor()

    results = {}

    # Logistic Regression
    lr = Pipeline([
        ("prep", preprocessor),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])
    lr.fit(X_train, y_train)
    results["Logistic Regression"] = evaluate("Logistic Regression", y_test, lr.predict(X_test))

    # Random Forest
    rf = Pipeline([
        ("prep", preprocessor),
        ("clf", RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=42, n_jobs=-1)),
    ])
    rf.fit(X_train, y_train)
    results["Random Forest"] = evaluate("Random Forest", y_test, rf.predict(X_test))

    # XGBoost
    label_map = {label: i for i, label in enumerate(RISK_ORDER)}
    y_train_enc = y_train.map(label_map)
    y_test_enc = y_test.map(label_map)
    sample_weight = compute_sample_weight(class_weight="balanced", y=y_train_enc)

    xgb_prep = build_preprocessor()
    X_train_t = xgb_prep.fit_transform(X_train)
    X_test_t = xgb_prep.transform(X_test)

    xgb = XGBClassifier(
        n_estimators=300, max_depth=6, learning_rate=0.1,
        objective="multi:softmax", num_class=len(RISK_ORDER),
        eval_metric="mlogloss", random_state=42, n_jobs=-1,
    )
    xgb.fit(X_train_t, y_train_enc, sample_weight=sample_weight)
    y_pred_enc = xgb.predict(X_test_t)
    inv_map = {v: k for k, v in label_map.items()}
    y_pred = pd.Series(y_pred_enc).map(inv_map)
    results["XGBoost"] = evaluate("XGBoost", y_test_enc.map(inv_map), y_pred)

    print("\n\n=== Ringkasan Macro F1 ===")
    for name, score in results.items():
        print(f"{name}: {score:.3f}")

    # feature importance dari RF sebagai referensi interpretasi
    feat_names = rf.named_steps["prep"].get_feature_names_out()
    importances = rf.named_steps["clf"].feature_importances_
    top_idx = np.argsort(importances)[::-1][:15]
    print("\n=== Top 15 Feature Importance (Random Forest) ===")
    for i in top_idx:
        print(f"{feat_names[i]}: {importances[i]:.4f}")


if __name__ == "__main__":
    main()
