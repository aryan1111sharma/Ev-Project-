"""
interactive_demo.py
Interactive terminal demo for EV Charging Failure Diagnosis.

  - Choose a preset example  OR  enter your own values live
  - See step-by-step prediction logs
  - SHAP output printed as ASCII bar chart in the terminal
  - Waterfall PNG saved to outputs/demo/

Run:  python interactive_demo.py
"""

import matplotlib
matplotlib.use("Agg")

import os, sys, time, warnings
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

VENDORS     = ["ABB", "BTC Power", "Delta", "Schneider", "Tritium"]
EV_MODELS   = ["BYD Atto 3", "Hyundai Ioniq5", "MG ZS EV", "Nissan Leaf", "Tata Nexon EV", "Tesla Model 3"]
ERROR_CODES = ["EVCommunicationError", "GenericError", "GroundFailure", "HighTemperature",
               "InternalError", "NoError", "OverCurrentFailure", "OverVoltage",
               "PowerMeterFailure", "UnderVoltage"]
STOP_REASONS= ["EVDisconnected", "EmergencyStop", "HardReset", "Local", "Timeout"]

# ── Preset examples ────────────────────────────────────────────────────────────
PRESETS = {
    "1": {
        "name": "Success  (normal full-charge session)",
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
    "2": {
        "name": "Communication_Timeout  (OCPP handshake failure)",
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
    "3": {
        "name": "Vehicle_Side_Abort  (EV refused charge, zero current)",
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
    "4": {
        "name": "Charger_Fault  (ground fault, contactor failed)",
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
    "5": {
        "name": "Safety_Cutoff  (insulation fault + high temperature)",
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

# ── Helpers ────────────────────────────────────────────────────────────────────
def log(tag, msg):
    print(f"  [{tag}] {msg}")

def section(title):
    print(f"\n{'=' * 62}")
    print(f"  {title}")
    print(f"{'=' * 62}")

def ask(prompt, default, cast=float, choices=None):
    """Prompt user for a value; press Enter to use default."""
    if choices:
        display = f"  {prompt}\n  Options: {choices}\n  >> "
    else:
        display = f"  {prompt} [default: {default}]: "
    while True:
        raw = input(display).strip()
        if raw == "":
            return default
        try:
            val = cast(raw)
            if choices and val not in choices:
                print(f"  Please choose from: {choices}")
                continue
            return val
        except (ValueError, TypeError):
            print(f"  Invalid input. Expected {cast.__name__}. Try again.")

def prepare(raw, le_vendor, le_ev, le_error, le_stop):
    """Encode categoricals + compute engineered features -> (1, 27) array."""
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
    return np.array([r[f] for f in FEATURES]).reshape(1, -1), r

def shap_ascii_bar(sv, max_len=28):
    """Return an ASCII bar for a SHAP value, scaled to max_len chars."""
    abs_max = 0.30
    length = int(abs(sv) / abs_max * max_len)
    length = min(length, max_len)
    if sv >= 0:
        return "[" + "#" * length + " " * (max_len - length) + "]  (+)"
    else:
        return "[" + "-" * length + " " * (max_len - length) + "]  (-)"

def print_shap_table(contributions, pred_class, top_n=10):
    print(f"\n  --- SHAP: Top {top_n} features driving -> {pred_class} ---")
    print(f"  {'Feature':<26s}  {'Value':>8s}  {'SHAP':>8s}  Impact Bar")
    print(f"  {'-'*26}  {'-'*8}  {'-'*8}  {'-'*36}")
    for feat, sv, val in contributions[:top_n]:
        bar = shap_ascii_bar(sv)
        direction = "(+) toward" if sv > 0 else "(-) against"
        print(f"  {feat:<26s}  {val:>8.2f}  {sv:>+8.4f}  {bar}  {direction}")

def run_prediction(raw, clf, explainer, base_values, le_vendor, le_ev, le_error, le_stop, plot_idx):
    """Full predict + explain pipeline for one session."""

    print()
    log("PREP", "Encoding categorical features...")
    X_ex, encoded = prepare(raw, le_vendor, le_ev, le_error, le_stop)
    log("PREP", f"  vendor={raw['vendor']} -> enc={encoded['vendor_enc']}")
    log("PREP", f"  ev_model={raw['ev_model']} -> enc={encoded['ev_model_enc']}")
    log("PREP", f"  error_code={raw['error_code']} -> enc={encoded['error_code_enc']}")
    log("PREP", f"  stop_reason={raw['stop_reason']} -> enc={encoded['stop_reason_enc']}")
    log("PREP", f"  [engineered] soc_delta            = {encoded['soc_delta']:.2f}")
    log("PREP", f"  [engineered] init_latency_total_s = {encoded['init_latency_total_s']:.2f}")
    log("PREP", f"  [engineered] energy_per_min       = {encoded['energy_per_min']:.4f}")
    log("PREP", f"  Feature vector shape: {X_ex.shape}  (1 sample x {X_ex.shape[1]} features)")

    print()
    log("MODEL", "Running Random Forest inference...")
    pred_label = clf.predict(X_ex)[0]
    pred_proba = clf.predict_proba(X_ex)[0]
    pred_class = CLASS_NAMES[pred_label]
    confidence = pred_proba[pred_label] * 100
    log("MODEL", f"  Trees voted -> winning class: {pred_class}")
    log("MODEL", f"  Confidence: {confidence:.1f}%")

    print()
    log("RESULT", f"*** PREDICTED CLASS: {pred_class} ***")
    print()
    print("  Class Probabilities:")
    for cls, prob in zip(CLASS_NAMES, pred_proba):
        filled = int(prob * 40)
        bar    = "#" * filled + "." * (40 - filled)
        marker = " << PREDICTED" if cls == pred_class else ""
        print(f"    {cls:28s}  [{bar}]  {prob*100:5.1f}%{marker}")

    print()
    log("SHAP", "Computing SHAP values (TreeExplainer)...")
    shap_raw = explainer.shap_values(X_ex)
    if isinstance(shap_raw, np.ndarray) and shap_raw.ndim == 3:
        sv = shap_raw[0, :, pred_label]
    else:
        sv = shap_raw[pred_label][0]
    bv = (base_values[pred_label]
          if hasattr(base_values, "__len__") else float(base_values))
    log("SHAP", f"  Base value (E[f(X)]) for '{pred_class}' = {bv:.4f}")
    log("SHAP", f"  Sum of SHAP values = {sv.sum():.4f}  (added to base value -> final score)")

    contributions = sorted(
        zip(FEATURES, sv, X_ex[0]),
        key=lambda x: abs(x[1]),
        reverse=True,
    )
    print_shap_table(contributions, pred_class, top_n=10)

    print()
    log("SHAP", "Saving waterfall plot...")
    explanation = shap.Explanation(
        values       = sv,
        base_values  = bv,
        data         = X_ex[0],
        feature_names= FEATURES,
    )
    fig = plt.figure(figsize=(11, 7))
    shap.plots.waterfall(explanation, max_display=12, show=False)
    plt.title(
        f"SHAP Waterfall  |  Predicted: {pred_class}  ({confidence:.1f}% confidence)",
        fontsize=12, fontweight="bold", pad=12,
    )
    fname    = f"demo_{plot_idx:02d}_{pred_class.lower().replace(' ', '_')}.png"
    out_path = os.path.join(DEMO_DIR, fname)
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    log("SHAP", f"  Waterfall PNG -> {out_path}")

    print()
    print("  SHAP legend:")
    print("    E[f(X)]   = baseline (average model output across training data)")
    print("    Red bars  = features that INCREASE score for this class")
    print("    Blue bars = features that DECREASE score for this class")
    print("    f(X)      = final model score for this prediction")
    print()

    return pred_class, confidence


def collect_custom_input():
    """Walk the user through entering all key feature values interactively."""
    section("CUSTOM INPUT  (press Enter to accept default)")

    print("  -- Vendor / EV Model --")
    vendor   = ask("Vendor", "Delta", str, VENDORS)
    ev_model = ask("EV Model", "Tesla Model 3", str, EV_MODELS)

    print("\n  -- OCPP Timing (seconds) --")
    boot   = ask("boot_notify_time_s", 1.0)
    auth   = ask("authorize_time_s",   2.0)
    start  = ask("start_tx_time_s",    1.0)
    hb     = ask("heartbeat_interval_s", 60, int)
    stop   = ask("stop_tx_time_s",     2.0)

    print("\n  -- Session / Energy --")
    dur    = ask("session_duration_min",  30.0)
    energy = ask("energy_delivered_kwh",  40.0)
    mcount = ask("meter_value_count",     20,   int)

    print("\n  -- Electrical --")
    curr   = ask("peak_current_A",  120.0)
    volt   = ask("peak_voltage_V",  400.0)

    print("\n  -- Battery State of Charge (%) --")
    soc_s  = ask("soc_start_pct",  20, int)
    soc_e  = ask("soc_end_pct",    80, int)

    print("\n  -- Diagnostic Flags (1 = OK / pass, 0 = FAIL) --")
    cable  = ask("cable_check_result",  1, int)
    pre    = ask("precharge_ok",        1, int)
    ins    = ask("insulation_ok",       1, int)
    cont   = ask("contactor_ok",        1, int)

    print("\n  -- Protocol Counters --")
    tout   = ask("timeout_count",        0, int)
    msgs   = ask("total_ocpp_messages", 25, int)
    auth_s = ask("authorize_success",    1, int)
    ch_in  = ask("charge_initiated",     1, int)

    print("\n  -- Error / Stop Reason --")
    error  = ask("error_code",  "NoError",       str, ERROR_CODES)
    stoprs = ask("stop_reason", "EVDisconnected", str, STOP_REASONS)

    return {
        "vendor": vendor, "ev_model": ev_model,
        "boot_notify_time_s": boot, "authorize_time_s": auth, "start_tx_time_s": start,
        "heartbeat_interval_s": hb, "meter_value_count": mcount, "stop_tx_time_s": stop,
        "session_duration_min": dur, "energy_delivered_kwh": energy,
        "peak_current_A": curr, "peak_voltage_V": volt,
        "soc_start_pct": soc_s, "soc_end_pct": soc_e,
        "cable_check_result": cable, "precharge_ok": pre,
        "insulation_ok": ins, "contactor_ok": cont,
        "timeout_count": tout, "total_ocpp_messages": msgs,
        "authorize_success": auth_s, "charge_initiated": ch_in,
        "error_code": error, "stop_reason": stoprs,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# STARTUP — load data, train model, init SHAP
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 62)
print("   EV CHARGING FAILURE DIAGNOSIS  --  INTERACTIVE DEMO")
print("   TEE7409 CA-03  |  Random Forest + SHAP XAI")
print("=" * 62)

log("INIT", "Loading dataset from data/ocpp_dataset.csv ...")
df = pd.read_csv(os.path.join("data", "ocpp_dataset.csv"))
log("INIT", f"  Dataset: {df.shape[0]} sessions  x  {df.shape[1]} columns")
log("INIT", f"  Classes: {dict(df['failure_type'].value_counts().items())}")

log("INIT", "Fitting label encoders ...")
le_vendor = LabelEncoder().fit(df["vendor"])
le_ev     = LabelEncoder().fit(df["ev_model"])
le_error  = LabelEncoder().fit(df["error_code"])
le_stop   = LabelEncoder().fit(df["stop_reason"])
log("INIT", f"  Vendors    : {list(le_vendor.classes_)}")
log("INIT", f"  EV Models  : {list(le_ev.classes_)}")
log("INIT", f"  Error Codes: {list(le_error.classes_)}")
log("INIT", f"  Stop Reasons:{list(le_stop.classes_)}")

log("INIT", "Preprocessing & feature engineering ...")
df["vendor_enc"]      = le_vendor.transform(df["vendor"])
df["ev_model_enc"]    = le_ev.transform(df["ev_model"])
df["error_code_enc"]  = le_error.transform(df["error_code"])
df["stop_reason_enc"] = le_stop.transform(df["stop_reason"])
df["soc_delta"]            = df["soc_end_pct"] - df["soc_start_pct"]
df["init_latency_total_s"] = df["boot_notify_time_s"] + df["authorize_time_s"] + df["start_tx_time_s"]
df["energy_per_min"]       = np.where(df["session_duration_min"] > 0,
                                       df["energy_delivered_kwh"] / df["session_duration_min"], 0.0)

X = df[FEATURES].values
y = df["failure_label"].values
X_train, _, y_train, _ = train_test_split(X, y, test_size=0.20, stratify=y, random_state=42)

log("TRAIN", "Training Random Forest (200 trees, depth=12) ...")
clf = RandomForestClassifier(n_estimators=200, max_depth=12, min_samples_split=5,
                              min_samples_leaf=2, class_weight="balanced",
                              random_state=42, n_jobs=-1)
clf.fit(X_train, y_train)
log("TRAIN", f"  Done. Trained on {X_train.shape[0]} samples.")

log("SHAP", "Initialising SHAP TreeExplainer ...")
explainer   = shap.TreeExplainer(clf)
base_values = explainer.expected_value
log("SHAP", "  Ready.")

print("\n" + "=" * 62)
print("  STARTUP COMPLETE  --  Model ready for predictions")
print("=" * 62)

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN LOOP
# ═══════════════════════════════════════════════════════════════════════════════
plot_counter = 1

while True:
    print()
    print("  +-------------------------------------------------+")
    print("  |          SELECT A TEST CASE                     |")
    print("  +-------------------------------------------------+")
    print("  |  1  Success                                     |")
    print("  |  2  Communication Timeout                       |")
    print("  |  3  Vehicle Side Abort                          |")
    print("  |  4  Charger Fault                               |")
    print("  |  5  Safety Cutoff                               |")
    print("  |  6  Enter custom values                         |")
    print("  |  0  Exit                                        |")
    print("  +-------------------------------------------------+")
    choice = input("  Your choice: ").strip()

    if choice == "0":
        print("\n  Goodbye!\n")
        break

    if choice in PRESETS:
        raw = dict(PRESETS[choice])
        section(f"PRESET {choice}: {raw.pop('name')}")
        print("\n  Input Features:")
        print(f"    {'vendor':<26s}  {raw['vendor']}")
        print(f"    {'ev_model':<26s}  {raw['ev_model']}")
        for k in ["peak_current_A", "peak_voltage_V", "timeout_count",
                  "session_duration_min", "energy_delivered_kwh",
                  "meter_value_count", "soc_start_pct", "soc_end_pct",
                  "cable_check_result", "precharge_ok", "insulation_ok", "contactor_ok",
                  "authorize_success", "charge_initiated",
                  "boot_notify_time_s", "authorize_time_s", "start_tx_time_s",
                  "error_code", "stop_reason"]:
            print(f"    {k:<26s}  {raw[k]}")
        raw_input = raw

    elif choice == "6":
        raw_input = collect_custom_input()
        section("CUSTOM INPUT  --  Running prediction")

    else:
        print("  Invalid choice. Please enter 0-6.")
        continue

    pred, conf = run_prediction(
        raw_input, clf, explainer, base_values,
        le_vendor, le_ev, le_error, le_stop, plot_counter
    )
    plot_counter += 1

    again = input("  Press Enter to test another session, or type 'q' to quit: ").strip()
    if again.lower() == "q":
        print("\n  Goodbye!\n")
        break
