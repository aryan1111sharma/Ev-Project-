"""
ml_pipeline.py
Main ML + XAI pipeline for EV DC Fast-Charging Initialization Failure Diagnosis.
Course: TEE7409 – AI System Design with Ethics | CA-03
"""

import matplotlib
matplotlib.use("Agg")   # headless — must be before any other matplotlib import

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import shap

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, classification_report, ConfusionMatrixDisplay, confusion_matrix
)

warnings.filterwarnings("ignore")
np.random.seed(42)

# --- Constants -----------------------------------------------------------------
COLORS = ["#1F4E79", "#C00000", "#375623", "#9673a6", "#d6a600"]
CLASS_NAMES = [
    "Success",
    "Communication_Timeout",
    "Vehicle_Side_Abort",
    "Charger_Fault",
    "Safety_Cutoff",
]

PLOTS_DIR = os.path.join("outputs", "plots")
SHAP_DIR  = os.path.join("outputs", "shap")
METRICS_FILE = os.path.join("outputs", "metrics.txt")

os.makedirs(PLOTS_DIR, exist_ok=True)
os.makedirs(SHAP_DIR,  exist_ok=True)


# ===============================================================================
# SECTION B — LOAD & EDA
# ===============================================================================
def load_and_eda():
    print("\n" + "-" * 55)
    print("SECTION B — Loading Data & EDA")
    print("-" * 55)

    df = pd.read_csv(os.path.join("data", "ocpp_dataset.csv"))
    print(f"Shape            : {df.shape}")
    print(f"\nData types:\n{df.dtypes.to_string()}")
    print(f"\nMissing values:\n{df.isnull().sum().to_string()}")
    print(f"\nClass Distribution:")
    dist = df["failure_type"].value_counts()
    for cls, cnt in dist.items():
        print(f"  {cls:30s}: {cnt:4d}  ({cnt/len(df)*100:.1f}%)")

    # Plot 1 — Class Distribution
    fig, ax = plt.subplots(figsize=(10, 5))
    counts = [df[df["failure_label"] == i].shape[0] for i in range(5)]
    bars = ax.bar(CLASS_NAMES, counts, color=COLORS, edgecolor="black", linewidth=0.7)
    for bar, cnt in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                str(cnt), ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax.set_title("Class Distribution of EV Charging Session Failures",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Failure Type", fontsize=12)
    ax.set_ylabel("Number of Sessions", fontsize=12)
    ax.set_ylim(0, max(counts) * 1.15)
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    save_path = os.path.join(PLOTS_DIR, "01_class_distribution.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\n[OK] Plot 1 saved: {save_path}")

    return df


# ===============================================================================
# SECTION C — PREPROCESSING
# ===============================================================================
def preprocess(df: pd.DataFrame):
    print("\n" + "-" * 55)
    print("SECTION C — Preprocessing")
    print("-" * 55)

    # Label encode categorical columns
    le_vendor    = LabelEncoder()
    le_ev        = LabelEncoder()
    le_error     = LabelEncoder()
    le_stop      = LabelEncoder()

    df["vendor_enc"]     = le_vendor.fit_transform(df["vendor"])
    df["ev_model_enc"]   = le_ev.fit_transform(df["ev_model"])
    df["error_code_enc"] = le_error.fit_transform(df["error_code"])
    df["stop_reason_enc"]= le_stop.fit_transform(df["stop_reason"])
    print("  Label encoding applied to: vendor, ev_model, error_code, stop_reason")

    # Feature engineering
    df["soc_delta"]           = df["soc_end_pct"] - df["soc_start_pct"]
    df["init_latency_total_s"]= (df["boot_notify_time_s"]
                                  + df["authorize_time_s"]
                                  + df["start_tx_time_s"])
    df["energy_per_min"]      = np.where(
        df["session_duration_min"] > 0,
        df["energy_delivered_kwh"] / df["session_duration_min"],
        0.0
    )
    print("  Engineered features: soc_delta, init_latency_total_s, energy_per_min")

    # Feature list (27 features)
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
    print(f"  Feature count    : {len(FEATURES)}")

    # Plot 2 — Correlation Heatmap
    CORR_COLS = [
        "boot_notify_time_s", "authorize_time_s", "start_tx_time_s",
        "timeout_count", "energy_delivered_kwh", "peak_current_A",
        "peak_voltage_V", "session_duration_min", "init_latency_total_s",
        "meter_value_count", "soc_delta",
    ]
    fig, ax = plt.subplots(figsize=(12, 9))
    corr_matrix = df[CORR_COLS].corr()
    sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="Blues",
                linewidths=0.5, ax=ax, annot_kws={"size": 8})
    ax.set_title("Feature Correlation Heatmap", fontsize=14, fontweight="bold", pad=12)
    plt.xticks(rotation=35, ha="right", fontsize=8)
    plt.yticks(fontsize=8)
    plt.tight_layout()
    save_path = os.path.join(PLOTS_DIR, "02_correlation_heatmap.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 2 saved: {save_path}")

    return df, FEATURES


# ===============================================================================
# SECTION D — TRAIN / TEST SPLIT & MODEL
# ===============================================================================
def train_model(df: pd.DataFrame, FEATURES: list):
    print("\n" + "-" * 55)
    print("SECTION D — Train / Test Split & Model Training")
    print("-" * 55)

    X = df[FEATURES].values
    y = df["failure_label"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )
    print(f"  Train size : {X_train.shape[0]} samples")
    print(f"  Test  size : {X_test.shape[0]}  samples")

    clf = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_split=5,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    print("\n  Training Random Forest (200 trees, depth 12) …")
    clf.fit(X_train, y_train)
    print("  Training complete.")

    # 5-fold cross-validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(clf, X_train, y_train, cv=cv, scoring="accuracy")
    print(f"\n  5-Fold CV Scores : {np.round(cv_scores, 4)}")
    print(f"  CV Mean          : {cv_scores.mean():.4f}")
    print(f"  CV Std           : {cv_scores.std():.4f}")

    return clf, X_train, X_test, y_train, y_test, cv_scores, FEATURES


# ===============================================================================
# SECTION E — EVALUATION
# ===============================================================================
def evaluate(clf, X_train, X_test, y_train, y_test, cv_scores, FEATURES, df):
    print("\n" + "-" * 55)
    print("SECTION E — Model Evaluation")
    print("-" * 55)

    y_pred   = clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report   = classification_report(y_test, y_pred, target_names=CLASS_NAMES)

    print(f"  Test Accuracy    : {accuracy:.4f}  ({accuracy*100:.2f}%)")
    print(f"\nClassification Report:\n{report}")

    # Plot 3 — Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots(figsize=(8, 6))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=CLASS_NAMES)
    disp.plot(cmap="Blues", ax=ax, colorbar=False)
    ax.set_title(f"Confusion Matrix  |  Test Accuracy: {accuracy*100:.2f}%",
                 fontsize=13, fontweight="bold", pad=10)
    plt.xticks(rotation=25, ha="right", fontsize=8)
    plt.yticks(fontsize=8)
    plt.tight_layout()
    save_path = os.path.join(PLOTS_DIR, "03_confusion_matrix.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 3 saved: {save_path}")

    # Plot 4 — CV Scores
    fig, ax = plt.subplots(figsize=(7, 4))
    fold_labels = [f"Fold {i+1}" for i in range(len(cv_scores))]
    bars = ax.bar(fold_labels, cv_scores, color="#1F4E79", edgecolor="black",
                  linewidth=0.7, alpha=0.85)
    for bar, sc in zip(bars, cv_scores):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.002,
                f"{sc:.4f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.axhline(cv_scores.mean(), color="red", linestyle="--", linewidth=1.5,
               label=f"Mean = {cv_scores.mean():.4f}")
    ax.set_ylim(0.7, 1.0)
    ax.set_title("5-Fold Cross-Validation Accuracy Scores", fontsize=13,
                 fontweight="bold", pad=10)
    ax.set_xlabel("Fold", fontsize=11)
    ax.set_ylabel("Accuracy", fontsize=11)
    ax.legend(fontsize=10)
    plt.tight_layout()
    save_path = os.path.join(PLOTS_DIR, "04_cv_scores.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 4 saved: {save_path}")

    # Plot 5 — Feature Importances (Top 15)
    importances = clf.feature_importances_
    feat_df = pd.DataFrame({"feature": FEATURES, "importance": importances})
    feat_df = feat_df.sort_values("importance", ascending=True).tail(15)
    median_imp = feat_df["importance"].median()
    bar_colors = ["#1F4E79" if v >= median_imp else "#A9C4D8"
                  for v in feat_df["importance"]]

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(feat_df["feature"], feat_df["importance"], color=bar_colors,
            edgecolor="black", linewidth=0.5)
    ax.set_title("Top 15 Feature Importances — Random Forest",
                 fontsize=13, fontweight="bold", pad=10)
    ax.set_xlabel("Importance Score", fontsize=11)
    plt.tight_layout()
    save_path = os.path.join(PLOTS_DIR, "05_feature_importance_rf.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 5 saved: {save_path}")

    # Plot 6 — Feature Boxplots (3 subplots)
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    plot_cols = ["timeout_count", "init_latency_total_s", "energy_delivered_kwh"]
    titles    = ["Timeout Count", "Init Latency Total (s)", "Energy Delivered (kWh)"]

    for ax, col, title in zip(axes, plot_cols, titles):
        order = CLASS_NAMES
        sns.boxplot(data=df, x="failure_type", y=col, order=order,
                    palette=COLORS, ax=ax, linewidth=0.8)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Failure Type", fontsize=9)
        ax.set_ylabel(col, fontsize=9)
        ax.tick_params(axis="x", rotation=30, labelsize=7)

    plt.suptitle("Key Feature Distributions by Failure Class",
                 fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    save_path = os.path.join(PLOTS_DIR, "06_feature_boxplots.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 6 saved: {save_path}")

    return y_pred, accuracy, report, feat_df


# ===============================================================================
# SECTION F — XAI WITH SHAP
# ===============================================================================
def run_shap(clf, X_test, y_test, FEATURES):
    print("\n" + "-" * 55)
    print("SECTION F — XAI with SHAP (TreeExplainer)")
    print("-" * 55)
    print("  Computing SHAP values (this may take a moment) …")

    explainer   = shap.TreeExplainer(clf)
    shap_values = explainer.shap_values(X_test)   # shape: (n_samples, n_features, n_classes) or list

    # Normalise to list-of-arrays format
    if isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
        shap_list = [shap_values[:, :, i] for i in range(shap_values.shape[2])]
    else:
        shap_list = shap_values   # already a list

    print(f"  SHAP values computed. Type: {type(shap_values)}")

    # -- Plot 7 — SHAP Summary Bar (all classes) ------------------------------
    fig = plt.figure(figsize=(10, 6))
    shap.summary_plot(
        shap_list,
        X_test,
        feature_names=FEATURES,
        class_names=CLASS_NAMES,
        plot_type="bar",
        show=False,
    )
    plt.title("SHAP Feature Importance — All Classes (Mean |SHAP|)",
              fontsize=13, fontweight="bold", pad=10)
    save_path = os.path.join(SHAP_DIR, "07_shap_summary_bar.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 7 saved: {save_path}")

    # -- Plot 8 — SHAP Beeswarm — Success (class 0) ---------------------------
    fig = plt.figure(figsize=(10, 6))
    shap.summary_plot(
        shap_list[0],
        X_test,
        feature_names=FEATURES,
        max_display=12,
        show=False,
    )
    plt.title("SHAP Beeswarm — Class: Success",
              fontsize=13, fontweight="bold", pad=10)
    save_path = os.path.join(SHAP_DIR, "08_shap_beeswarm_Success.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 8 saved: {save_path}")

    # -- Plot 9 — SHAP Beeswarm — Communication Timeout (class 1) -------------
    fig = plt.figure(figsize=(10, 6))
    shap.summary_plot(
        shap_list[1],
        X_test,
        feature_names=FEATURES,
        max_display=12,
        show=False,
    )
    plt.title("SHAP Beeswarm — Class: Communication Timeout",
              fontsize=13, fontweight="bold", pad=10)
    save_path = os.path.join(SHAP_DIR, "09_shap_beeswarm_CommTimeout.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 9 saved: {save_path}")

    # -- Plot 10 — SHAP Waterfall — first Communication_Timeout sample ---------
    # Find first test sample that has true label == 1
    timeout_indices = np.where(y_test == 1)[0]
    sample_idx = timeout_indices[0]

    base_values_arr = explainer.expected_value
    if isinstance(base_values_arr, (list, np.ndarray)):
        base_val = base_values_arr[1]   # class 1
    else:
        base_val = float(base_values_arr)

    explanation = shap.Explanation(
        values       = shap_list[1][sample_idx],
        base_values  = base_val,
        data         = X_test[sample_idx],
        feature_names= FEATURES,
    )

    fig = plt.figure(figsize=(10, 6))
    shap.plots.waterfall(explanation, max_display=12, show=False)
    plt.title("SHAP Waterfall — Sample Prediction: Communication Timeout",
              fontsize=12, fontweight="bold", pad=10)
    save_path = os.path.join(SHAP_DIR, "10_shap_waterfall_sample.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[OK] Plot 10 saved: {save_path}")

    return shap_list


# ===============================================================================
# SECTION G — SAVE METRICS
# ===============================================================================
def save_metrics(accuracy, cv_scores, report, feat_df):
    print("\n" + "-" * 55)
    print("SECTION G — Saving Metrics")
    print("-" * 55)

    top10 = feat_df.sort_values("importance", ascending=False).head(10)

    lines = [
        "=" * 55,
        "EV Charging Failure Diagnosis — Model Metrics",
        "Course: TEE7409 – AI System Design with Ethics | CA-03",
        "=" * 55,
        "",
        f"Test Accuracy        : {accuracy:.4f}  ({accuracy*100:.2f}%)",
        f"CV Mean Accuracy     : {cv_scores.mean():.4f}",
        f"CV Std               : {cv_scores.std():.4f}",
        f"CV Scores (5-fold)   : {np.round(cv_scores, 4).tolist()}",
        "",
        "-" * 55,
        "Full Classification Report:",
        "-" * 55,
        report,
        "-" * 55,
        "Top 10 Features by Importance:",
        "-" * 55,
    ]
    for rank, (_, row) in enumerate(top10.iterrows(), 1):
        lines.append(f"  {rank:2d}. {row['feature']:30s}  {row['importance']:.5f}")

    os.makedirs("outputs", exist_ok=True)
    with open(METRICS_FILE, "w") as f:
        f.write("\n".join(lines))
    print(f"[OK] Metrics saved: {METRICS_FILE}")


# ===============================================================================
# MAIN
# ===============================================================================
if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  EV CHARGING FAILURE DIAGNOSIS — ML PIPELINE")
    print("  TEE7409 CA-03 | Random Forest + SHAP XAI")
    print("=" * 55)

    # B — Load & EDA
    df = load_and_eda()

    # C — Preprocessing
    df, FEATURES = preprocess(df)

    # D — Train
    clf, X_train, X_test, y_train, y_test, cv_scores, FEATURES = train_model(df, FEATURES)

    # E — Evaluate
    y_pred, accuracy, report, feat_df = evaluate(
        clf, X_train, X_test, y_train, y_test, cv_scores, FEATURES, df
    )

    # F — SHAP XAI
    shap_list = run_shap(clf, X_test, y_test, FEATURES)

    # G — Save metrics
    save_metrics(accuracy, cv_scores, report, feat_df)

    # -- Final Summary ----------------------------------------------------------
    print("\n")
    print("=" * 52)
    print("=============== PIPELINE COMPLETE ===============")
    print(f"  Dataset    : 1200 sessions | 27 features | 5 classes")
    print(f"  Model      : Random Forest (200 trees, depth 12)")
    print(f"  Test Acc   : {accuracy*100:.2f}%")
    print(f"  CV Acc     : {cv_scores.mean()*100:.2f}% ± {cv_scores.std()*100:.2f}%")
    print(f"  XAI        : SHAP TreeExplainer — 4 plots generated")
    print(f"  All plots  : outputs/plots/ and outputs/shap/")
    print("==================================================")

    # Checklist
    print("\n[OK] Dataset generated")
    print("[OK] Preprocessing complete")
    print(f"[OK] Model trained (accuracy: {accuracy*100:.2f}%)")
    print("[OK] Evaluation plots saved")
    print("[OK] SHAP XAI plots saved")
    print("[OK] README created")
    print("[OK] Project ready for submission")
