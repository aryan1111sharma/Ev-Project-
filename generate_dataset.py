"""
generate_dataset.py
Generates a synthetic but realistic OCPP log dataset with 1200 charging sessions.
Course: TEE7409 – AI System Design with Ethics | CA-03
"""

import numpy as np
import pandas as pd
import os

np.random.seed(42)

# --- Class sizes ---------------------------------------------------------------
N_TOTAL = 1200
CLASS_COUNTS = {
    0: 480,   # Success
    1: 240,   # Communication_Timeout
    2: 216,   # Vehicle_Side_Abort
    3: 144,   # Charger_Fault
    4: 120,   # Safety_Cutoff
}
CLASS_NAMES = {
    0: "Success",
    1: "Communication_Timeout",
    2: "Vehicle_Side_Abort",
    3: "Charger_Fault",
    4: "Safety_Cutoff",
}

VENDORS     = ["ABB", "Schneider", "Delta", "BTC Power", "Tritium"]
EV_MODELS   = ["Tesla Model 3", "Nissan Leaf", "Hyundai Ioniq5",
                "Tata Nexon EV", "MG ZS EV", "BYD Atto 3"]

ERROR_CODES = {
    # Added cross-class overlap so error_code alone can't perfectly separate classes
    0: ["NoError", "NoError", "NoError", "GenericError"],
    1: ["GenericError", "InternalError", "GenericError", "NoError"],
    2: ["EVCommunicationError", "NoError", "GenericError", "EVCommunicationError"],
    3: ["PowerMeterFailure", "GroundFailure", "OverCurrentFailure", "UnderVoltage", "NoError"],
    4: ["OverVoltage", "OverCurrentFailure", "HighTemperature", "OverCurrentFailure"],
}
STOP_REASONS = {
    # Added overlap so stop_reason is noisy too
    0: ["EVDisconnected", "EVDisconnected", "Local"],
    1: ["Timeout", "Timeout", "EVDisconnected"],
    2: ["EVDisconnected", "Local", "EVDisconnected"],
    3: ["HardReset", "HardReset", "Local"],
    4: ["EmergencyStop", "EmergencyStop", "HardReset"],
}


def generate_class(label: int, n: int, session_start: int) -> pd.DataFrame:
    rng = np.random  # global seed already set

    rows = {}

    # session_id / charger_id / vendor / ev_model
    rows["session_id"]  = [f"SES{session_start + i}" for i in range(n)]
    rows["charger_id"]  = [f"CP{rng.randint(1, 21):02d}" for _ in range(n)]
    rows["vendor"]      = rng.choice(VENDORS,    n)
    rows["ev_model"]    = rng.choice(EV_MODELS,  n)

    # timing columns — overlapping ranges to create realistic boundary confusion
    if label == 0:
        rows["boot_notify_time_s"] = rng.uniform(0.1,  1.2,  n)   # slightly wider
        rows["authorize_time_s"]   = rng.uniform(0.2,  2.5,  n)
        rows["start_tx_time_s"]    = rng.uniform(0.5,  4.0,  n)
    elif label == 1:
        rows["boot_notify_time_s"] = rng.uniform(1.0,  10.0, n)   # overlaps with class 0 upper
        rows["authorize_time_s"]   = rng.uniform(3.0,  30.0, n)
        rows["start_tx_time_s"]    = rng.uniform(5.0,  60.0, n)
    else:
        rows["boot_notify_time_s"] = rng.uniform(0.1,  2.0,  n)
        rows["authorize_time_s"]   = rng.uniform(0.2,  4.0,  n)
        rows["start_tx_time_s"]    = rng.uniform(0.5,  8.0,  n)

    rows["heartbeat_interval_s"] = rng.choice([30, 60, 120], n)

    # meter_value_count
    if label == 0:
        rows["meter_value_count"] = rng.randint(8,  31, n)
    elif label == 1:
        rows["meter_value_count"] = rng.randint(0,  4,  n)
    else:
        rows["meter_value_count"] = rng.randint(0,  7,  n)

    # stop_tx_time_s
    if label == 0:
        rows["stop_tx_time_s"] = rng.uniform(1.0, 3.0, n)
    else:
        rows["stop_tx_time_s"] = rng.uniform(0.3, 2.0, n)

    # session_duration_min
    if label == 0:
        rows["session_duration_min"] = rng.uniform(15, 60, n)
    elif label == 1:
        rows["session_duration_min"] = rng.uniform(0,  5,  n)
    else:
        rows["session_duration_min"] = rng.uniform(0,  10, n)

    # energy_delivered_kwh
    if label == 0:
        rows["energy_delivered_kwh"] = rng.uniform(10, 80, n)
    elif label == 1:
        rows["energy_delivered_kwh"] = rng.uniform(0,  2,  n)
    else:
        rows["energy_delivered_kwh"] = rng.uniform(0,  8,  n)

    # peak_current_A — overlapping ranges between Success and Safety_Cutoff
    if label == 0:
        rows["peak_current_A"] = rng.uniform(70,  155, n)
    elif label == 4:
        rows["peak_current_A"] = rng.uniform(100, 200, n)   # overlaps with class 0 upper
    else:
        rows["peak_current_A"] = rng.uniform(0,   80,  n)   # overlaps with class 0 lower

    # peak_voltage_V — overlapping ranges
    if label == 0:
        rows["peak_voltage_V"] = rng.uniform(360, 430, n)
    elif label == 4:
        rows["peak_voltage_V"] = rng.uniform(410, 480, n)   # overlaps with class 0 upper
    else:
        rows["peak_voltage_V"] = rng.uniform(200, 420, n)

    # soc
    soc_start = rng.randint(10, 96, n)
    rows["soc_start_pct"] = soc_start
    if label == 0:
        soc_end = np.minimum(soc_start + rng.randint(30, 51, n), 100)
    else:
        soc_end = np.minimum(soc_start + rng.randint(0,  6,  n), 100)
    rows["soc_end_pct"] = soc_end

    # binary diagnostic flags
    if label == 0:
        rows["cable_check_result"] = np.ones(n, dtype=int)
        rows["precharge_ok"]       = np.ones(n, dtype=int)
        rows["insulation_ok"]      = np.ones(n, dtype=int)
        rows["contactor_ok"]       = np.ones(n, dtype=int)
    elif label == 4:   # Safety_Cutoff
        rows["cable_check_result"] = np.ones(n, dtype=int)
        rows["precharge_ok"]       = np.ones(n, dtype=int)
        rows["insulation_ok"]      = rng.choice([0, 1], n)
        rows["contactor_ok"]       = np.ones(n, dtype=int)
    elif label == 3:   # Charger_Fault
        rows["cable_check_result"] = rng.choice([0, 1], n)
        rows["precharge_ok"]       = rng.choice([0, 1], n)
        rows["insulation_ok"]      = rng.choice([0, 1], n)
        rows["contactor_ok"]       = rng.choice([0, 1], n)
    elif label == 2:   # Vehicle_Side_Abort
        rows["cable_check_result"] = np.ones(n, dtype=int)
        rows["precharge_ok"]       = rng.choice([0, 1], n)
        rows["insulation_ok"]      = np.ones(n, dtype=int)
        rows["contactor_ok"]       = np.ones(n, dtype=int)
    else:              # Timeout
        rows["cable_check_result"] = np.ones(n, dtype=int)
        rows["precharge_ok"]       = np.ones(n, dtype=int)
        rows["insulation_ok"]      = np.ones(n, dtype=int)
        rows["contactor_ok"]       = np.ones(n, dtype=int)

    # timeout_count
    if label == 0:
        rows["timeout_count"] = np.zeros(n, dtype=int)
    elif label == 1:
        rows["timeout_count"] = rng.randint(3, 11, n)
    else:
        rows["timeout_count"] = rng.randint(0, 3,  n)

    # total_ocpp_messages (derived)
    rows["total_ocpp_messages"] = (
        rows["meter_value_count"]
        + rng.randint(4, 9, n)
        + rows["timeout_count"]
    )

    # authorize_success
    if label in [0, 4, 2]:
        rows["authorize_success"] = np.ones(n, dtype=int)
    else:  # Timeout or Charger_Fault → sometimes fails
        rows["authorize_success"] = rng.choice([0, 1], n)

    # charge_initiated
    if label in [0, 4]:
        rows["charge_initiated"] = np.ones(n, dtype=int)
    else:
        rows["charge_initiated"] = rng.choice([0, 1], n)

    # error_code
    rows["error_code"] = [rng.choice(ERROR_CODES[label]) for _ in range(n)]

    # stop_reason
    rows["stop_reason"] = [rng.choice(STOP_REASONS[label]) for _ in range(n)]

    # labels
    rows["failure_label"] = np.full(n, label, dtype=int)
    rows["failure_type"]  = [CLASS_NAMES[label]] * n

    return pd.DataFrame(rows)


def main():
    print("=" * 55)
    print(" Generating OCPP Synthetic Dataset")
    print("=" * 55)

    frames = []
    session_cursor = 1000
    for label, count in CLASS_COUNTS.items():
        df_class = generate_class(label, count, session_cursor)
        frames.append(df_class)
        session_cursor += count
        print(f"  Class {label} ({CLASS_NAMES[label]:25s}): {count} sessions generated")

    df = pd.concat(frames, ignore_index=True)

    # --- Inject realistic noise to prevent 100% accuracy ---
    rng2 = np.random.default_rng(99)

    # Add Gaussian noise to continuous features (5% of range)
    float_cols = [
        "boot_notify_time_s", "authorize_time_s", "start_tx_time_s",
        "stop_tx_time_s", "session_duration_min", "energy_delivered_kwh",
        "peak_current_A", "peak_voltage_V",
    ]
    for col in float_cols:
        noise_scale = df[col].std() * 0.12
        df[col] = (df[col] + rng2.normal(0, noise_scale, len(df))).clip(lower=0)

    # Randomly flip ~6% of binary diagnostic flags (realistic sensor/log errors)
    flag_cols = ["cable_check_result", "precharge_ok", "insulation_ok", "contactor_ok",
                 "authorize_success", "charge_initiated"]
    flip_mask = rng2.random((len(df), len(flag_cols))) < 0.06
    for j, col in enumerate(flag_cols):
        df[col] = np.where(flip_mask[:, j], 1 - df[col], df[col]).astype(int)

    # Randomly reassign timeout_count for ~5% of Success rows (logging glitches)
    success_mask = (df["failure_label"] == 0) & (rng2.random(len(df)) < 0.05)
    df.loc[success_mask, "timeout_count"] = rng2.integers(1, 4, success_mask.sum())

    # Aggressively blur stop_reason — ~12% of rows get a neighbour class value
    all_stop = ["EVDisconnected", "Timeout", "Local", "HardReset", "EmergencyStop"]
    blur_stop = rng2.random(len(df)) < 0.12
    df.loc[blur_stop, "stop_reason"] = rng2.choice(all_stop, blur_stop.sum())

    # Blur error_code — ~10% of rows get a neighbouring code
    all_errors = ["NoError", "GenericError", "InternalError",
                  "EVCommunicationError", "PowerMeterFailure",
                  "GroundFailure", "OverCurrentFailure", "OverVoltage",
                  "HighTemperature", "UnderVoltage"]
    blur_err = rng2.random(len(df)) < 0.10
    df.loc[blur_err, "error_code"] = rng2.choice(all_errors, blur_err.sum())

    # Increase numeric noise — add heavier perturbation to timing features
    for col in ["boot_notify_time_s", "authorize_time_s", "start_tx_time_s"]:
        extra_noise = rng2.normal(0, df[col].std() * 0.18, len(df))
        df[col] = (df[col] + extra_noise).clip(lower=0.01)

    # Shuffle the full dataset
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    # Save
    out_path = os.path.join("data", "ocpp_dataset.csv")
    os.makedirs("data", exist_ok=True)
    df.to_csv(out_path, index=False)

    print("\n[OK] Dataset saved to:", out_path)
    print("\nShape:", df.shape)
    print("\nClass Distribution:")
    dist = df["failure_type"].value_counts()
    for cls, cnt in dist.items():
        print(f"  {cls:30s}: {cnt:4d}  ({cnt/len(df)*100:.1f}%)")

    print("\nFirst 3 rows:")
    print(df.head(3).to_string())
    print("=" * 55)


if __name__ == "__main__":
    main()
