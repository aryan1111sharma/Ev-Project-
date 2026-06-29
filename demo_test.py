"""
demo_test.py
Live demonstration of the EV Charging Failure Diagnosis model.

Tests 5 hand-crafted examples (one per failure class) and shows:
  - Predicted class + confidence probabilities
  - SHAP waterfall explanation (why this prediction was made)
  - Top contributing features with direction of push

Run:  python demo_test.py
"""

import matplotlib
matplotlib.use("Agg")   # headless rendering

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import shap

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

warnings.filterwarnings("ignore")
np.random.seed(42)

# ── Constants ──────────────────────────────────────────────────────────────────
CLASS_NAMES = [
    "Success",
    "Communication_Timeout",
    "Vehicle_Side_Abort",
    "Charger_Fault",
    "Safety_Cutoff",
]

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

DEMO_DIR = os.path.join("outputs", "demo")
os.makedirs(DEMO_DIR, exist_ok=True)

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 1 — Load dataset and train model
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 62)
print("   EV CHARGING FAILURE DIAGNOSIS — LIVE DEMO")
print("=" * 62)

print("\n[1/4]  Loading dataset and training Random Forest model...")

df = pd.read_csv(os.path.join("data", "ocpp_dataset.csv"))

# Fit label encoders on the full dataset (same as ml_pipeline.py)
le_vendor = LabelEncoder().fit(df["vendor"])
le_ev     = LabelEncoder().fit(df["ev_model"])
le_error  = LabelEncoder().fit(df["error_code"])
le_stop   = LabelEncoder().fit(df["stop_reason"])

# Apply encoders
df["vendor_enc"]      = le_vendor.transform(df["vendor"])
df["ev_model_enc"]    = le_ev.transform(df["ev_model"])
df["error_code_enc"]  = le_error.transform(df["error_code"])
df["stop_reason_enc"] = le_stop.transform(df["stop_reason"])

# Feature engineering
df["soc_delta"]            = df["soc_end_pct"] - df["soc_start_pct"]
df["init_latency_total_s"] = (df["boot_notify_time_s"]
                               + df["authorize_time_s"]
                               + df["start_tx_time_s"])
df["energy_per_min"] = np.where(
    df["session_duration_min"] > 0,
    df["energy_delivered_kwh"] / df["session_duration_min"],
    0.0,
)

X = df[FEATURES].values
y = df["failure_label"].values
X_train, _, y_train, _ = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42
)

clf = RandomForestClassifier(
    n_estimators=200, max_depth=12, min_samples_split=5,
    min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=-1,
)
clf.fit(X_train, y_train)
print(f"       Trained on {X_train.shape[0]} samples  |  27 features  |  5 classes")

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 2 — Initialise SHAP TreeExplainer
# ═══════════════════════════════════════════════════════════════════════════════
print("\n[2/4]  Initialising SHAP TreeExplainer...")
explainer   = shap.TreeExplainer(clf)
base_values = explainer.expected_value   # ndarray of shape (n_classes,)
print("       SHAP explainer ready.")

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 3 — Define 5 demo examples (one per failure class)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n[3/4]  5 hand-crafted test cases defined:\n")

EXAMPLES = [
    # ── Example 1: SUCCESS ────────────────────────────────────────────────────
    {
        "title": "Example 1",
        "expected": "Success",
        "description": "Normal DC fast-charge session, no faults, full energy delivery",
        # raw categorical values (will be encoded automatically)
        "vendor": "Delta",  "ev_model": "Tesla Model 3",
        "error_code": "NoError",  "stop_reason": "EVDisconnected",
        # OCPP timing (seconds)
        "boot_notify_time_s": 0.45,  "authorize_time_s": 1.20,  "start_tx_time_s": 0.85,
        "heartbeat_interval_s": 60,  "stop_tx_time_s": 2.10,
        # Energy / session
        "session_duration_min": 42.0,  "energy_delivered_kwh": 58.0,
        "meter_value_count": 28,
        # Electrical
        "peak_current_A": 135.0,  "peak_voltage_V": 398.0,
        # Battery
        "soc_start_pct": 18,  "soc_end_pct": 88,
        # Diagnostic flags (1 = OK)
        "cable_check_result": 1,  "precharge_ok": 1,
        "insulation_ok": 1,  "contactor_ok": 1,
        # Protocol
        "timeout_count": 0,  "total_ocpp_messages": 32,
        "authorize_success": 1,  "charge_initiated": 1,
    },

    # ── Example 2: COMMUNICATION TIMEOUT ────────────────────────────────────
    {
        "title": "Example 2",
        "expected": "Communication_Timeout",
        "description": "OCPP handshake failed — high latency, repeated timeouts, no charge",
        "vendor": "Tritium",  "ev_model": "BYD Atto 3",
        "error_code": "GenericError",  "stop_reason": "Timeout",
        "boot_notify_time_s": 9.50,  "authorize_time_s": 14.20,  "start_tx_time_s": 18.00,
        "heartbeat_interval_s": 30,  "stop_tx_time_s": 1.50,
        "session_duration_min": 1.8,  "energy_delivered_kwh": 0.3,
        "meter_value_count": 2,
        "peak_current_A": 4.5,  "peak_voltage_V": 218.0,
        "soc_start_pct": 42,  "soc_end_pct": 43,
        "cable_check_result": 1,  "precharge_ok": 1,
        "insulation_ok": 1,  "contactor_ok": 1,
        "timeout_count": 14,  "total_ocpp_messages": 7,
        "authorize_success": 0,  "charge_initiated": 0,
    },

    # ── Example 3: VEHICLE SIDE ABORT ───────────────────────────────────────
    {
        "title": "Example 3",
        "expected": "Vehicle_Side_Abort",
        "description": "EV refused charge — near-zero current, charge never initiated, aborted quickly",
        "vendor": "Tritium",  "ev_model": "Tesla Model 3",
        "error_code": "GenericError",  "stop_reason": "Timeout",
        "boot_notify_time_s": 0.80,  "authorize_time_s": 3.50,  "start_tx_time_s": 0.90,
        "heartbeat_interval_s": 30,  "stop_tx_time_s": 1.80,
        "session_duration_min": 4.0,  "energy_delivered_kwh": 2.5,
        "meter_value_count": 4,
        "peak_current_A": 0.0,  "peak_voltage_V": 218.0,
        "soc_start_pct": 60,  "soc_end_pct": 64,
        "cable_check_result": 1,  "precharge_ok": 0,
        "insulation_ok": 1,  "contactor_ok": 1,
        "timeout_count": 2,  "total_ocpp_messages": 13,
        "authorize_success": 1,  "charge_initiated": 0,
    },

    # ── Example 4: CHARGER FAULT ────────────────────────────────────────────
    {
        "title": "Example 4",
        "expected": "Charger_Fault",
        "description": "Contactor and pre-charge failed — ground fault error, hard reset triggered",
        "vendor": "Schneider",  "ev_model": "Nissan Leaf",
        "error_code": "GroundFailure",  "stop_reason": "HardReset",
        "boot_notify_time_s": 1.80,  "authorize_time_s": 2.50,  "start_tx_time_s": 2.00,
        "heartbeat_interval_s": 60,  "stop_tx_time_s": 1.50,
        "session_duration_min": 2.5,  "energy_delivered_kwh": 1.2,
        "meter_value_count": 3,
        "peak_current_A": 52.0,  "peak_voltage_V": 510.0,
        "soc_start_pct": 30,  "soc_end_pct": 31,
        "cable_check_result": 1,  "precharge_ok": 0,
        "insulation_ok": 1,  "contactor_ok": 0,
        "timeout_count": 2,  "total_ocpp_messages": 9,
        "authorize_success": 0,  "charge_initiated": 0,
    },

    # ── Example 5: SAFETY CUTOFF ────────────────────────────────────────────
    {
        "title": "Example 5",
        "expected": "Safety_Cutoff",
        "description": "Insulation fault + high temperature — emergency stop triggered by BMS",
        "vendor": "ABB",  "ev_model": "BYD Atto 3",
        "error_code": "HighTemperature",  "stop_reason": "EmergencyStop",
        "boot_notify_time_s": 1.50,  "authorize_time_s": 2.00,  "start_tx_time_s": 3.50,
        "heartbeat_interval_s": 120,  "stop_tx_time_s": 1.20,
        "session_duration_min": 4.2,  "energy_delivered_kwh": 2.8,
        "meter_value_count": 3,
        "peak_current_A": 96.0,  "peak_voltage_V": 430.0,
        "soc_start_pct": 80,  "soc_end_pct": 83,
        "cable_check_result": 1,  "precharge_ok": 1,
        "insulation_ok": 0,  "contactor_ok": 1,
        "timeout_count": 2,  "total_ocpp_messages": 9,
        "authorize_success": 1,  "charge_initiated": 1,
    },
]

for ex in EXAMPLES:
    print(f"  {ex['title']:10s}  Expected -> {ex['expected']:28s}  {ex['description']}")

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 4 — Helper: encode raw example into feature vector
# ═══════════════════════════════════════════════════════════════════════════════
def prepare_example(raw: dict) -> np.ndarray:
    """Encode categorical fields + compute engineered features, return (1, 27) array."""
    r = dict(raw)
    r["vendor_enc"]      = int(le_vendor.transform([r["vendor"]])[0])
    r["ev_model_enc"]    = int(le_ev.transform([r["ev_model"]])[0])
    r["error_code_enc"]  = int(le_error.transform([r["error_code"]])[0])
    r["stop_reason_enc"] = int(le_stop.transform([r["stop_reason"]])[0])
    r["soc_delta"]            = r["soc_end_pct"] - r["soc_start_pct"]
    r["init_latency_total_s"] = (r["boot_notify_time_s"]
                                  + r["authorize_time_s"]
                                  + r["start_tx_time_s"])
    r["energy_per_min"] = (r["energy_delivered_kwh"] / r["session_duration_min"]
                           if r["session_duration_min"] > 0 else 0.0)
    return np.array([r[f] for f in FEATURES]).reshape(1, -1)


# ═══════════════════════════════════════════════════════════════════════════════
# STEP 5 — Predict + SHAP explain each example
# ═══════════════════════════════════════════════════════════════════════════════
print("\n[4/4]  Running predictions + SHAP explanations...\n")

all_correct = True

for i, ex in enumerate(EXAMPLES, 1):
    title    = ex["title"]
    expected = ex["expected"]
    desc     = ex["description"]

    print("-" * 62)
    print(f"  {title}  |  {desc}")
    print("-" * 62)

    X_ex = prepare_example(ex)

    # ── Prediction ──────────────────────────────────────────────────────────
    pred_label = clf.predict(X_ex)[0]
    pred_proba = clf.predict_proba(X_ex)[0]
    pred_class = CLASS_NAMES[pred_label]
    correct    = "[CORRECT]" if pred_class == expected else f"[WRONG - expected {expected}]"
    if pred_class != expected:
        all_correct = False

    print(f"\n  Predicted  :  {pred_class}  [{correct}]")
    print(f"  Confidence :  {pred_proba[pred_label]*100:.1f}%\n")

    print("  Class Probabilities:")
    for cls, prob in zip(CLASS_NAMES, pred_proba):
        filled = int(prob * 36)
        bar    = "#" * filled + "." * (36 - filled)
        marker = " <<" if cls == pred_class else ""
        print(f"    {cls:28s}  {bar}  {prob*100:5.1f}%{marker}")

    # ── SHAP values for predicted class ─────────────────────────────────────
    shap_raw = explainer.shap_values(X_ex)   # (1, 27, 5) or list of (1,27)
    if isinstance(shap_raw, np.ndarray) and shap_raw.ndim == 3:
        sv = shap_raw[0, :, pred_label]
    else:
        sv = shap_raw[pred_label][0]

    bv = (base_values[pred_label]
          if hasattr(base_values, "__len__") else float(base_values))

    # ── Top 8 features (terminal table) ─────────────────────────────────────
    contributions = sorted(
        zip(FEATURES, sv, X_ex[0]),
        key=lambda x: abs(x[1]),
        reverse=True,
    )
    print(f"\n  Top 8 SHAP features driving prediction -> {pred_class}:")
    print(f"    {'Feature':<28s}  {'Raw Value':>10s}  {'SHAP':>9s}  Direction")
    print(f"    {'-'*28}  {'-'*10}  {'-'*9}  -------------------------")
    for feat, sv_val, raw_val in contributions[:8]:
        direction = "(+) PUSHES toward class" if sv_val > 0 else "(-) PULLS away from class"
        print(f"    {feat:<28s}  {raw_val:>10.3f}  {sv_val:>+9.4f}  {direction}")

    # ── SHAP waterfall plot (saved to disk) ──────────────────────────────────
    explanation = shap.Explanation(
        values       = sv,
        base_values  = bv,
        data         = X_ex[0],
        feature_names= FEATURES,
    )
    fig = plt.figure(figsize=(11, 7))
    shap.plots.waterfall(explanation, max_display=12, show=False)
    plt.title(
        f"{title}  |  Predicted: {pred_class}\n{desc}",
        fontsize=11, fontweight="bold", pad=12,
    )
    plot_name = f"demo_{i:02d}_{pred_class.lower().replace(' ', '_')}.png"
    out_path  = os.path.join(DEMO_DIR, plot_name)
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\n  [SHAP plot saved] -> {out_path}")
    print()

# ── Summary ──────────────────────────────────────────────────────────────────
print("-" * 62)
print("\n  DEMO COMPLETE")
status = "All 5/5 predictions correct!" if all_correct else "Check above -- some predictions may differ."
print(f"  Result  : {status}")
print(f"  Plots   : {DEMO_DIR}/  (one waterfall PNG per example)")
print("\n  How to read a SHAP waterfall plot:")
print("    E[f(X)]   = model's average prediction (base value)")
print("    Red bars  = features pushing prediction HIGHER (toward this class)")
print("    Blue bars = features pushing prediction LOWER (away from this class)")
print("    f(X)      = final prediction score for this sample")
print()
