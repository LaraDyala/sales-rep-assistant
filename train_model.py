# train_model.py – MODEL: will an order line make a loss (profit < 0)?
# First:  python prepare.py      Run:  python train_model.py
# Data comes from the database; the trained model is saved to a file that api.py only reads.
import logging
import sqlite3
import sys

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from prepare import BASE_DIR, DB_FILE, LOG_FILE, LOG_FORMAT

MODEL_FILE = BASE_DIR / "model" / "loss_model.joblib"
TEXT_COLUMNS = ["category", "sub_category"]
NUMBER_COLUMNS = ["sales", "discount"]
FEATURES = TEXT_COLUMNS + NUMBER_COLUMNS       # what the prediction is based on
THRESHOLD = 0.5                                # loss risk of 50 % or more -> warning

log = logging.getLogger("model")


def main():
    # 1. DATA FROM THE DATABASE. Kaggle rows only: orders added in the app may lack profit
    if not DB_FILE.exists():
        log.error("Database %s not found", DB_FILE.name)
        print("No database yet. Run first: python prepare.py")
        sys.exit(1)
    db = sqlite3.connect(DB_FILE)
    try:
        df = pd.read_sql("SELECT category, sub_category, sales, discount, profit "
                         "FROM orders WHERE source = 'kaggle'", db)
    finally:
        db.close()

    # 2. FEATURES AND TARGET
    X = df[FEATURES]                           # no profit here: the rep does not know it before the sale
    y = (df["profit"] < 0).astype(int)         # 1 – loss, 0 – no loss

    # 3. SPLIT: the model learns on 80 %, 20 % is held back for an honest check
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42)

    # 4. PREPROCESSING + MODEL in one pipeline. Text -> 0/1 columns (one-hot)
    encoder = ColumnTransformer(
        [("text", OneHotEncoder(handle_unknown="ignore"), TEXT_COLUMNS)],
        remainder="passthrough",               # numbers stay as they are
    )
    model = Pipeline([
        ("encoder", encoder),
        ("forest", RandomForestClassifier(n_estimators=200, max_depth=12, min_samples_leaf=5,
                                          class_weight="balanced", random_state=42)),
    ])
    model.fit(X_train, y_train)                # training on train only

    # 5. EVALUATION on rows the model has never seen. [:, 1] – probability of class 1 (loss)
    p_loss = model.predict_proba(X_test)[:, 1]
    warned = (p_loss >= THRESHOLD).astype(int)
    metrics = {
        "recall": round(float(recall_score(y_test, warned)), 3),        # share of losses caught
        "precision": round(float(precision_score(y_test, warned)), 3),  # share of warnings that were right
        "roc_auc": round(float(roc_auc_score(y_test, p_loss)), 3),
    }
    # baseline without a model: "a discount of 30 % or more means a loss"
    rule = (X_test["discount"] >= 0.3).astype(int)
    rule_recall = round(float(recall_score(y_test, rule)), 3)
    rule_precision = round(float(precision_score(y_test, rule)), 3)

    # 6. SAVE the model together with the threshold and metrics
    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump({"model": model, "threshold": THRESHOLD, "metrics": metrics}, MODEL_FILE)
    log.info("Model trained on %s rows, tested on %s: %s", len(X_train), len(X_test), metrics)

    print(f"Loss-making lines in the data: {y.mean():.1%}")
    print(f"Model: caught {metrics['recall']:.1%} of losses, warnings right {metrics['precision']:.1%}")
    print(f"Rule:  caught {rule_recall:.1%} of losses, warnings right {rule_precision:.1%}")
    print(f"Model ROC AUC: {metrics['roc_auc']}. Saved: {MODEL_FILE.name}")


if __name__ == "__main__":
    logging.basicConfig(filename=LOG_FILE, encoding="utf-8", level=logging.INFO, format=LOG_FORMAT)
    main()
