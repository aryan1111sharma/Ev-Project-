"""
Utility module for EV Charging Failure Diagnosis dashboard. Provides data loading,
preprocessing, model training, and inference helpers. Mirrors the logic of
ml_pipeline.py and interactive_demo.py exactly.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import (
    StratifiedKFold,
    cross_val_score,
    train_test_split,
)
from sklearn.preprocessing import LabelEncoder

# ── Constants ──────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_PATH    = PROJECT_ROOT / "data" / "ocpp_dataset.csv"
PLOTS_DIR    = PROJECT_ROOT / "outputs" / "plots"
SHAP_DIR     = PROJECT_ROOT / "outputs" / "shap"

CLASS_NAMES = [
    "Success",
    "Communication_Timeout",
    "Vehicle_Side_Abort",
    "Charger_Fault",
    "Safety_Cutoff",
]

CLASS_COLORS = {
    "Success":               "#10b981",  # emerald
    "Communication_Timeout": "#f59e0b",  # amber
    "Vehicle_Side_Abort":    "#3b82f6",  # blue
    "Charger_Fault":         "#ef4444",  # red
    "Safety_Cutoff":         "#a855f7",  # purple
}

FEATURES = [
    "boot_notify_time_s", "authorize_time_s", "start_tx_time_s",
    "heartbeat_interval_s", "meter_value_count", "stop_tx_time_s",
    "session_duration_min", "energy_delivered_kwh", "peak_current_A",
    "peak_voltage_V", "soc_start_pct", "soc_end_pct", "soc_delta",
    "cable_check_result", "precharge_ok", "insulation_ok", "contactor_ok",
    "timeout_count", "total_ocpp_messages", "authorize_success",
    "charge_initiated", "vendor_enc", "ev_model_enc", "error_code_enc",
    "stop_reason_enc", "init_latency_total_s", "energy_per_min",
]
# Total: 27 features in this exact order. Do not reorder.

VENDOR_CHOICES      = ["ABB", "BTC Power", "Delta", "Schneider", "Tritium"]
EV_MODEL_CHOICES    = ["BYD Atto 3", "Hyundai Ioniq5", "MG ZS EV",
                       "Nissan Leaf", "Tata Nexon EV", "Tesla Model 3"]
ERROR_CODE_CHOICES  = ["EVCommunicationError", "GenericError", "GroundFailure",
                       "HighTemperature", "InternalError", "NoError",
                       "OverCurrentFailure", "OverVoltage", "PowerMeterFailure",
                       "UnderVoltage"]
STOP_REASON_CHOICES = ["EVDisconnected", "EmergencyStop", "HardReset",
                       "Local", "Timeout"]

RF_HYPERPARAMS = {
    "n_estimators": 200,
    "max_depth": 12,
    "min_samples_split": 5,
    "min_samples_leaf": 2,
    "class_weight": "balanced",
    "random_state": 42,
    "n_jobs": -1,
}

PRESETS = {
    "Success (normal full-charge session)": {
        "vendor": "Delta", "ev_model": "Tesla Model 3",
        "boot_notify_time_s": 0.45, "authorize_time_s": 1.20, "start_tx_time_s": 0.85,
        "heartbeat_interval_s": 60, "meter_value_count": 28, "stop_tx_time_s": 2.10,
        "session_duration_min": 42.0, "energy_delivered_kwh": 58.0,
        "peak_current_A": 135.0, "peak_voltage_V": 398.0,
        "soc_start_pct": 18, "soc_end_pct": 88,
        "cable_check_result": 1, "precharge_ok": 1, "insulation_ok": 1, "contactor_ok": 1,
        "timeout_count": 0, "total_ocpp_messages": 32, "authorize_success": 1, "charge_initiated": 1,
        "error_code": "NoError", "stop_reason": "EVDisconnected",
    },
    "Communication_Timeout (OCPP handshake failure)": {
        "vendor": "Tritium", "ev_model": "BYD Atto 3",
        "boot_notify_time_s": 9.50, "authorize_time_s": 14.20, "start_tx_time_s": 18.00,
        "heartbeat_interval_s": 30, "meter_value_count": 2, "stop_tx_time_s": 1.50,
        "session_duration_min": 1.8, "energy_delivered_kwh": 0.3,
        "peak_current_A": 4.5, "peak_voltage_V": 218.0,
        "soc_start_pct": 42, "soc_end_pct": 43,
        "cable_check_result": 1, "precharge_ok": 1, "insulation_ok": 1, "contactor_ok": 1,
        "timeout_count": 14, "total_ocpp_messages": 7, "authorize_success": 0, "charge_initiated": 0,
        "error_code": "GenericError", "stop_reason": "Timeout",
    },
    "Vehicle_Side_Abort (EV refused charge, zero current)": {
        "vendor": "Tritium", "ev_model": "Tesla Model 3",
        "boot_notify_time_s": 0.80, "authorize_time_s": 3.50, "start_tx_time_s": 0.90,
        "heartbeat_interval_s": 30, "meter_value_count": 4, "stop_tx_time_s": 1.80,
        "session_duration_min": 4.0, "energy_delivered_kwh": 2.5,
        "peak_current_A": 0.0, "peak_voltage_V": 218.0,
        "soc_start_pct": 60, "soc_end_pct": 64,
        "cable_check_result": 1, "precharge_ok": 0, "insulation_ok": 1, "contactor_ok": 1,
        "timeout_count": 2, "total_ocpp_messages": 13, "authorize_success": 1, "charge_initiated": 0,
        "error_code": "GenericError", "stop_reason": "Timeout",
    },
    "Charger_Fault (ground fault, contactor failed)": {
        "vendor": "Schneider", "ev_model": "Nissan Leaf",
        "boot_notify_time_s": 1.80, "authorize_time_s": 2.50, "start_tx_time_s": 2.00,
        "heartbeat_interval_s": 60, "meter_value_count": 3, "stop_tx_time_s": 1.50,
        "session_duration_min": 2.5, "energy_delivered_kwh": 1.2,
        "peak_current_A": 52.0, "peak_voltage_V": 510.0,
        "soc_start_pct": 30, "soc_end_pct": 31,
        "cable_check_result": 1, "precharge_ok": 0, "insulation_ok": 1, "contactor_ok": 0,
        "timeout_count": 2, "total_ocpp_messages": 9, "authorize_success": 0, "charge_initiated": 0,
        "error_code": "GroundFailure", "stop_reason": "HardReset",
    },
    "Safety_Cutoff (insulation fault + high temperature)": {
        "vendor": "ABB", "ev_model": "BYD Atto 3",
        "boot_notify_time_s": 1.50, "authorize_time_s": 2.00, "start_tx_time_s": 3.50,
        "heartbeat_interval_s": 120, "meter_value_count": 3, "stop_tx_time_s": 1.20,
        "session_duration_min": 4.2, "energy_delivered_kwh": 2.8,
        "peak_current_A": 96.0, "peak_voltage_V": 430.0,
        "soc_start_pct": 80, "soc_end_pct": 83,
        "cable_check_result": 1, "precharge_ok": 1, "insulation_ok": 0, "contactor_ok": 1,
        "timeout_count": 2, "total_ocpp_messages": 9, "authorize_success": 1, "charge_initiated": 1,
        "error_code": "HighTemperature", "stop_reason": "EmergencyStop",
    },
}

# ── Functions ──────────────────────────────────────────────────────────────────

def load_data() -> pd.DataFrame:
    """Read the OCPP dataset CSV and return the raw DataFrame.

    Reads from DATA_PATH (resolved relative to this file, not CWD).
    """
    return pd.read_csv(DATA_PATH)


def fit_encoders(df: pd.DataFrame) -> dict:
    """Fit four LabelEncoders on the full dataset.

    Returns a dict keyed by 'vendor', 'ev_model', 'error_code', 'stop_reason',
    each value being a fitted LabelEncoder.
    """
    return {
        "vendor":      LabelEncoder().fit(df["vendor"]),
        "ev_model":    LabelEncoder().fit(df["ev_model"]),
        "error_code":  LabelEncoder().fit(df["error_code"]),
        "stop_reason": LabelEncoder().fit(df["stop_reason"]),
    }


def preprocess(df: pd.DataFrame, encoders: dict) -> tuple[np.ndarray, np.ndarray]:
    """Apply encoders and engineer features.

    Returns (X, y) where X has shape (n, 27) in FEATURES order and y is the
    failure_label column as a 1-D integer array.
    """
    df = df.copy()

    df["vendor_enc"]      = encoders["vendor"].transform(df["vendor"])
    df["ev_model_enc"]    = encoders["ev_model"].transform(df["ev_model"])
    df["error_code_enc"]  = encoders["error_code"].transform(df["error_code"])
    df["stop_reason_enc"] = encoders["stop_reason"].transform(df["stop_reason"])

    df["soc_delta"]            = df["soc_end_pct"] - df["soc_start_pct"]
    df["init_latency_total_s"] = (df["boot_notify_time_s"]
                                  + df["authorize_time_s"]
                                  + df["start_tx_time_s"])
    df["energy_per_min"]       = np.where(
        df["session_duration_min"] > 0,
        df["energy_delivered_kwh"] / df["session_duration_min"],
        0.0,
    )

    X = df[FEATURES].values
    y = df["failure_label"].values
    return X, y


def train_model(
    X: np.ndarray, y: np.ndarray
) -> tuple[RandomForestClassifier, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Stratified 80/20 split, then fit a RandomForestClassifier.

    Returns (model, X_train, X_test, y_train, y_test).
    Hyperparameters are taken from RF_HYPERPARAMS; split uses random_state=42.
    """
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )
    model = RandomForestClassifier(**RF_HYPERPARAMS)
    model.fit(X_train, y_train)
    return model, X_train, X_test, y_train, y_test


def get_shap_explainer(model: RandomForestClassifier) -> shap.TreeExplainer:
    """Return a shap.TreeExplainer wrapping the fitted RandomForest model."""
    return shap.TreeExplainer(model)


def prepare_single_input(raw: dict, encoders: dict) -> np.ndarray:
    """Convert a raw UI input dict into a (1, 27) array ready for model.predict().

    Encodes the 4 categorical fields using the provided encoders, computes the
    3 engineered features, then assembles values in FEATURES order.
    Mirrors interactive_demo.py's prepare() function exactly.
    """
    r = dict(raw)

    r["vendor_enc"]      = int(encoders["vendor"].transform([r["vendor"]])[0])
    r["ev_model_enc"]    = int(encoders["ev_model"].transform([r["ev_model"]])[0])
    r["error_code_enc"]  = int(encoders["error_code"].transform([r["error_code"]])[0])
    r["stop_reason_enc"] = int(encoders["stop_reason"].transform([r["stop_reason"]])[0])

    r["soc_delta"]            = r["soc_end_pct"] - r["soc_start_pct"]
    r["init_latency_total_s"] = (r["boot_notify_time_s"]
                                  + r["authorize_time_s"]
                                  + r["start_tx_time_s"])
    r["energy_per_min"] = (
        r["energy_delivered_kwh"] / r["session_duration_min"]
        if r["session_duration_min"] > 0
        else 0.0
    )

    return np.array([r[f] for f in FEATURES]).reshape(1, -1)


def compute_metrics(
    model: RandomForestClassifier,
    X_test: np.ndarray,
    y_test: np.ndarray,
) -> dict:
    """Compute evaluation metrics on the held-out test set.

    Returns a dict with keys:
      'accuracy'              – float
      'classification_report' – dict (from classification_report output_dict=True)
      'confusion_matrix'      – np.ndarray of shape (5, 5)
      'feature_importances'   – list of (feature_name, importance) tuples,
                                sorted by importance descending
    """
    y_pred = model.predict(X_test)

    acc = float((y_pred == y_test).mean())

    report = classification_report(
        y_test, y_pred, target_names=CLASS_NAMES, output_dict=True
    )

    cm = confusion_matrix(y_test, y_pred)

    importances = sorted(
        zip(FEATURES, model.feature_importances_),
        key=lambda t: t[1],
        reverse=True,
    )

    return {
        "accuracy":               acc,
        "classification_report":  report,
        "confusion_matrix":       cm,
        "feature_importances":    importances,
    }


def compute_cv_scores(X_train: np.ndarray, y_train: np.ndarray) -> np.ndarray:
    """Run 5-fold stratified cross-validation with a fresh RandomForestClassifier.

    Returns an array of 5 accuracy scores. Uses RF_HYPERPARAMS and the same
    StratifiedKFold setup as ml_pipeline.py.
    """
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    model = RandomForestClassifier(**RF_HYPERPARAMS)
    return cross_val_score(model, X_train, y_train, cv=cv, scoring="accuracy")
