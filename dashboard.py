# ── A: Page Config & Imports ───────────────────────────────────────────────────
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import shap
from pathlib import Path
from PIL import Image

from dashboard_utils import (
    PROJECT_ROOT, DATA_PATH, PLOTS_DIR, SHAP_DIR,
    CLASS_NAMES, CLASS_COLORS, FEATURES,
    VENDOR_CHOICES, EV_MODEL_CHOICES, ERROR_CODE_CHOICES, STOP_REASON_CHOICES,
    PRESETS, RF_HYPERPARAMS,
    load_data, fit_encoders, preprocess, train_model, get_shap_explainer,
    prepare_single_input, compute_metrics, compute_cv_scores,
)

st.set_page_config(
    page_title="EV Charging Failure Diagnosis",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── B: Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Hide default Streamlit chrome */
    #MainMenu, header, footer { visibility: hidden; }

    /* Metric cards */
    [data-testid="metric-container"] {
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 1rem;
        background: #131829;
    }

    /* Section headers */
    h2 {
        border-left: 4px solid #06b6d4;
        padding-left: 12px;
    }

    /* Prediction result card */
    .prediction-card {
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 1rem;
    }

    /* Governance cards */
    .gov-card {
        border-radius: 12px;
        padding: 1.5rem;
        background: #131829;
        border-left: 3px solid #06b6d4;
        margin-bottom: 1rem;
    }

    /* Expander label — slightly smaller and lighter */
    [data-testid="stExpander"] summary {
        font-size: 0.9rem;
        font-weight: 400;
    }
</style>
""", unsafe_allow_html=True)

# ── C: Cached Pipeline ─────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="⚡ Training model and warming up SHAP...")
def load_pipeline():
    df = load_data()
    encoders = fit_encoders(df)
    X, y = preprocess(df, encoders)
    model, X_train, X_test, y_train, y_test = train_model(X, y)
    explainer = get_shap_explainer(model)
    return df, encoders, model, X_train, X_test, y_train, y_test, explainer


@st.cache_data(show_spinner=False)
def cached_metrics(_model, X_test, y_test):
    # Leading underscore on _model tells Streamlit not to hash the sklearn object
    return compute_metrics(_model, X_test, y_test)


@st.cache_data(show_spinner="Running 5-fold cross-validation...")
def cached_cv_scores(X_train, y_train):
    return compute_cv_scores(X_train, y_train)


# ── D: Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("# ⚡ EV Diagnosis")
    st.caption("AI System Design with Ethics — TEE7409 CA-03")
    st.divider()

    section = st.radio(
        "Navigation",
        [
            "📊 Overview",
            "🔍 Dataset Explorer",
            "⚡ Live Prediction",
            "📈 Model Insights",
            "⚖️ Ethics & Governance",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("Aryan Sharma · M.Tech AI/ML")
    st.caption("Symbiosis Institute of Technology")


# ── E: Render Functions ────────────────────────────────────────────────────────

def render_overview(df, model, X_test, y_test):
    st.markdown("# ⚡ EV Charging Failure Diagnosis")
    st.markdown(
        "*Explainable AI for diagnosing OCPP-protocol DC fast-charger failures*"
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Test Accuracy", "98.75%")
    c2.metric("CV Mean Accuracy", "98.44%", delta="± 0.74%")
    c3.metric("Total Sessions", "1,200")
    c4.metric("Failure Classes", "5")

    st.divider()

    left, right = st.columns([3, 2])

    with left:
        counts = df["failure_type"].value_counts()
        colors = [CLASS_COLORS.get(c, "#64748b") for c in counts.index]
        fig_donut = go.Figure(data=[go.Pie(
            labels=counts.index.tolist(),
            values=counts.values.tolist(),
            hole=0.4,
            marker=dict(colors=colors),
            textinfo="label+percent+value",
        )])
        fig_donut.update_layout(
            title="Failure Class Distribution",
            height=420,
            margin=dict(l=0, r=0, t=40, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", y=-0.2),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with right:
        st.markdown("### 🎯 What This System Does")
        st.markdown("""
- **OCPP Log Analysis** — Parses OCPP 1.6 protocol message sequences from
  DC fast-charging sessions to extract 27 engineered features
- **5 Failure Modes** — Classifies sessions into *Success*,
  *Communication Timeout*, *Vehicle Side Abort*, *Charger Fault*,
  and *Safety Cutoff*
- **Random Forest (200 trees)** — Ensemble classifier trained on 1,200
  sessions with balanced class weights and stratified 80/20 split
- **SHAP-based Explanations** — Every prediction includes a per-feature
  attribution waterfall chart, making each diagnosis fully auditable
""")

    st.divider()
    st.markdown("### 🏗️ Pipeline Architecture")

    stages = [
        "OCPP Logs",
        "Feature<br>Engineering",
        "Random Forest<br>(200 trees)",
        "SHAP<br>Explainer",
        "Diagnosis +<br>Reasoning",
    ]
    box_fills = ["#1e2d40", "#1e2d40", "#0e4f6b", "#1e2d40", "#0d4a2e"]
    n = len(stages)
    gap = 1.0 / n

    fig_arch = go.Figure()
    for i, (stage, fill) in enumerate(zip(stages, box_fills)):
        xc = gap * i + gap / 2
        bw = gap * 0.72
        fig_arch.add_shape(
            type="rect",
            x0=xc - bw / 2, y0=0.1, x1=xc + bw / 2, y1=0.9,
            fillcolor=fill,
            line=dict(color="#06b6d4", width=1),
        )
        fig_arch.add_annotation(
            x=xc, y=0.5, text=stage,
            showarrow=False, font=dict(size=10, color="white"),
            align="center",
        )
        if i < n - 1:
            next_xc = gap * (i + 1) + gap / 2
            fig_arch.add_annotation(
                ax=xc + bw / 2 + 0.005, ay=0.5,
                x=next_xc - bw / 2 - 0.005, y=0.5,
                axref="x", ayref="y", xref="x", yref="y",
                arrowhead=2, arrowwidth=2, arrowcolor="#06b6d4",
                text="",
            )

    fig_arch.update_layout(
        height=100,
        margin=dict(l=0, r=0, t=5, b=5),
        xaxis=dict(visible=False, range=[0, 1]),
        yaxis=dict(visible=False, range=[0, 1]),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_arch, use_container_width=True)


def render_dataset_explorer(df):
    st.markdown("## 🔍 Dataset Explorer")
    st.caption("1,200 OCPP charging session logs with 28 raw features")

    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        failure_types = st.multiselect(
            "Failure Type", CLASS_NAMES, default=CLASS_NAMES
        )
    with fc2:
        vendors = st.multiselect("Vendor", VENDOR_CHOICES, default=VENDOR_CHOICES)
    with fc3:
        ev_models = st.multiselect(
            "EV Model", EV_MODEL_CHOICES, default=EV_MODEL_CHOICES
        )

    filtered = df[
        df["failure_type"].isin(failure_types)
        & df["vendor"].isin(vendors)
        & df["ev_model"].isin(ev_models)
    ]
    st.metric("Filtered Sessions", f"Showing {len(filtered)} of {len(df)} sessions")

    tab1, tab2, tab3 = st.tabs(
        ["📋 Raw Data", "📊 Feature Distributions", "🏷️ Categorical Breakdowns"]
    )

    with tab1:
        st.dataframe(filtered.head(100), use_container_width=True, height=400)
        st.caption("Showing first 100 rows of filtered data")

    with tab2:
        row1c1, row1c2 = st.columns(2)
        with row1c1:
            fig = px.box(
                filtered, x="failure_type", y="peak_current_A",
                color="failure_type", color_discrete_map=CLASS_COLORS,
                title="Peak Current (A) by Failure Type",
            )
            fig.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig, use_container_width=True)
        with row1c2:
            fig = px.box(
                filtered, x="failure_type", y="timeout_count",
                color="failure_type", color_discrete_map=CLASS_COLORS,
                title="Timeout Count by Failure Type",
            )
            fig.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig, use_container_width=True)

        row2c1, row2c2 = st.columns(2)
        with row2c1:
            fig = px.box(
                filtered, x="failure_type", y="session_duration_min",
                color="failure_type", color_discrete_map=CLASS_COLORS,
                title="Session Duration (min) by Failure Type",
            )
            fig.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig, use_container_width=True)
        with row2c2:
            fig = px.box(
                filtered, x="failure_type", y="energy_delivered_kwh",
                color="failure_type", color_discrete_map=CLASS_COLORS,
                title="Energy Delivered (kWh) by Failure Type",
            )
            fig.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig, use_container_width=True)

    with tab3:
        ec_data = (
            filtered.groupby(["error_code", "failure_type"])
            .size()
            .reset_index(name="count")
        )
        fig_ec = px.bar(
            ec_data, x="error_code", y="count", color="failure_type",
            color_discrete_map=CLASS_COLORS,
            title="Error Code Distribution by Failure Type",
            barmode="stack",
        )
        fig_ec.update_layout(height=400, xaxis_tickangle=-30)
        st.plotly_chart(fig_ec, use_container_width=True)

        sr_data = (
            filtered.groupby(["stop_reason", "failure_type"])
            .size()
            .reset_index(name="count")
        )
        fig_sr = px.bar(
            sr_data, x="stop_reason", y="count", color="failure_type",
            color_discrete_map=CLASS_COLORS,
            title="Stop Reason Distribution by Failure Type",
            barmode="stack",
        )
        fig_sr.update_layout(height=400)
        st.plotly_chart(fig_sr, use_container_width=True)


def render_live_prediction(df, encoders, model, explainer):
    # Session state initialisation
    if "prediction_made" not in st.session_state:
        st.session_state.prediction_made = False
    if "current_inputs" not in st.session_state:
        st.session_state.current_inputs = dict(
            PRESETS["Success (normal full-charge session)"]
        )
    # Version counter: bumped on preset change to force widget re-initialisation
    if "_input_version" not in st.session_state:
        st.session_state._input_version = 0

    st.markdown("## ⚡ Live Failure Diagnosis")
    st.caption("Configure session parameters or load a preset, then diagnose.")

    input_col, result_col = st.columns([2, 3])

    with input_col:
        # ── Preset selector ────────────────────────────────────────────────────
        preset_keys = ["-- Custom --"] + list(PRESETS.keys())

        def _on_preset_change():
            chosen = st.session_state["_preset_sel"]
            if chosen != "-- Custom --":
                st.session_state.current_inputs = dict(PRESETS[chosen])
                st.session_state._input_version += 1

        st.selectbox(
            "📁 Load Preset Scenario",
            preset_keys,
            key="_preset_sel",
            index=1,
            on_change=_on_preset_change,
        )

        inp = st.session_state.current_inputs
        v = st.session_state._input_version  # used in widget keys to force refresh

        # ── Expander 1: Vehicle & Charger ──────────────────────────────────────
        with st.expander("🚗 Vehicle & Charger", expanded=True):
            vendor = st.selectbox(
                "Vendor", VENDOR_CHOICES,
                index=VENDOR_CHOICES.index(inp["vendor"]),
                key=f"vendor_{v}",
            )
            ev_model = st.selectbox(
                "EV Model", EV_MODEL_CHOICES,
                index=EV_MODEL_CHOICES.index(inp["ev_model"]),
                key=f"ev_model_{v}",
            )

        # ── Expander 2: Timing ─────────────────────────────────────────────────
        with st.expander("⏱️ Timing (seconds)", expanded=True):
            tc1, tc2 = st.columns(2)
            with tc1:
                boot_notify_time_s = st.number_input(
                    "Boot Notify", min_value=0.0, max_value=60.0,
                    value=float(inp["boot_notify_time_s"]),
                    step=0.1, format="%.2f", key=f"boot_{v}",
                )
                start_tx_time_s = st.number_input(
                    "Start Transaction", min_value=0.0, max_value=120.0,
                    value=float(inp["start_tx_time_s"]),
                    step=0.1, format="%.2f", key=f"start_tx_{v}",
                )
                heartbeat_interval_s = st.selectbox(
                    "Heartbeat Interval (s)", [30, 60, 120],
                    index=[30, 60, 120].index(int(inp["heartbeat_interval_s"])),
                    key=f"hb_{v}",
                )
            with tc2:
                authorize_time_s = st.number_input(
                    "Authorize", min_value=0.0, max_value=60.0,
                    value=float(inp["authorize_time_s"]),
                    step=0.1, format="%.2f", key=f"auth_t_{v}",
                )
                stop_tx_time_s = st.number_input(
                    "Stop Transaction", min_value=0.0, max_value=10.0,
                    value=float(inp["stop_tx_time_s"]),
                    step=0.1, format="%.2f", key=f"stop_tx_{v}",
                )

        # ── Expander 3: Energy & SOC ───────────────────────────────────────────
        with st.expander("⚡ Energy & SOC", expanded=True):
            ec1, ec2 = st.columns(2)
            with ec1:
                session_duration_min = st.number_input(
                    "Duration (min)", min_value=0.0, max_value=90.0,
                    value=float(inp["session_duration_min"]),
                    step=0.5, format="%.1f", key=f"dur_{v}",
                )
                peak_current_A = st.number_input(
                    "Peak Current (A)", min_value=0.0, max_value=500.0,
                    value=float(inp["peak_current_A"]),
                    step=1.0, format="%.1f", key=f"curr_{v}",
                )
                soc_start_pct = st.slider(
                    "SOC Start (%)", 0, 100, int(inp["soc_start_pct"]),
                    key=f"soc_s_{v}",
                )
            with ec2:
                energy_delivered_kwh = st.number_input(
                    "Energy (kWh)", min_value=0.0, max_value=100.0,
                    value=float(inp["energy_delivered_kwh"]),
                    step=0.5, format="%.1f", key=f"energy_{v}",
                )
                peak_voltage_V = st.number_input(
                    "Peak Voltage (V)", min_value=0.0, max_value=600.0,
                    value=float(inp["peak_voltage_V"]),
                    step=1.0, format="%.1f", key=f"volt_{v}",
                )
                soc_end_pct = st.slider(
                    "SOC End (%)", 0, 100, int(inp["soc_end_pct"]),
                    key=f"soc_e_{v}",
                )

        # ── Expander 4: Safety Checks & Counters ───────────────────────────────
        with st.expander("🛡️ Safety Checks & Counters", expanded=True):
            sc1, sc2 = st.columns(2)
            with sc1:
                cable_check_result = st.toggle(
                    "Cable Check OK", value=bool(inp["cable_check_result"]),
                    key=f"cable_{v}",
                )
                insulation_ok = st.toggle(
                    "Insulation OK", value=bool(inp["insulation_ok"]),
                    key=f"insul_{v}",
                )
                meter_value_count = st.number_input(
                    "Meter Value Count", min_value=0, max_value=30,
                    value=int(inp["meter_value_count"]), step=1,
                    key=f"meter_{v}",
                )
            with sc2:
                precharge_ok = st.toggle(
                    "Precharge OK", value=bool(inp["precharge_ok"]),
                    key=f"pre_{v}",
                )
                contactor_ok = st.toggle(
                    "Contactor OK", value=bool(inp["contactor_ok"]),
                    key=f"cont_{v}",
                )
                total_ocpp_messages = st.number_input(
                    "Total OCPP Messages", min_value=0, max_value=100,
                    value=int(inp["total_ocpp_messages"]), step=1,
                    key=f"ocpp_{v}",
                )

        # ── Expander 5: Session Outcome ────────────────────────────────────────
        with st.expander("🚦 Session Outcome", expanded=True):
            oc1, oc2 = st.columns(2)
            with oc1:
                timeout_count = st.number_input(
                    "Timeout Count", min_value=0, max_value=20,
                    value=int(inp["timeout_count"]), step=1,
                    key=f"to_{v}",
                )
                authorize_success = st.toggle(
                    "Authorize Success", value=bool(inp["authorize_success"]),
                    key=f"auth_ok_{v}",
                )
                charge_initiated = st.toggle(
                    "Charge Initiated", value=bool(inp["charge_initiated"]),
                    key=f"chg_{v}",
                )
            with oc2:
                error_code = st.selectbox(
                    "Error Code", ERROR_CODE_CHOICES,
                    index=ERROR_CODE_CHOICES.index(inp["error_code"]),
                    key=f"err_{v}",
                )
                stop_reason = st.selectbox(
                    "Stop Reason", STOP_REASON_CHOICES,
                    index=STOP_REASON_CHOICES.index(inp["stop_reason"]),
                    key=f"stop_{v}",
                )

        if st.button("🔍 Diagnose Session", type="primary", use_container_width=True):
            st.session_state.prediction_made = True

    # ── Result column ──────────────────────────────────────────────────────────
    with result_col:
        if not st.session_state.prediction_made:
            st.info(
                "👈 Configure session parameters and click "
                "**Diagnose Session** to see results."
            )
        else:
            raw = {
                "vendor": vendor,
                "ev_model": ev_model,
                "boot_notify_time_s": boot_notify_time_s,
                "authorize_time_s": authorize_time_s,
                "start_tx_time_s": start_tx_time_s,
                "heartbeat_interval_s": heartbeat_interval_s,
                "meter_value_count": meter_value_count,
                "stop_tx_time_s": stop_tx_time_s,
                "session_duration_min": session_duration_min,
                "energy_delivered_kwh": energy_delivered_kwh,
                "peak_current_A": peak_current_A,
                "peak_voltage_V": peak_voltage_V,
                "soc_start_pct": soc_start_pct,
                "soc_end_pct": soc_end_pct,
                "cable_check_result": int(cable_check_result),
                "precharge_ok": int(precharge_ok),
                "insulation_ok": int(insulation_ok),
                "contactor_ok": int(contactor_ok),
                "timeout_count": timeout_count,
                "total_ocpp_messages": total_ocpp_messages,
                "authorize_success": int(authorize_success),
                "charge_initiated": int(charge_initiated),
                "error_code": error_code,
                "stop_reason": stop_reason,
            }

            x_single = prepare_single_input(raw, encoders)
            pred_label = int(model.predict(x_single)[0])
            pred_proba = model.predict_proba(x_single)[0]
            pred_class = CLASS_NAMES[pred_label]
            confidence = pred_proba[pred_label] * 100

            color = CLASS_COLORS[pred_class]
            st.markdown(
                f"""
                <div class="prediction-card"
                     style="background: linear-gradient(135deg, {color}20, {color}10);
                            border: 2px solid {color};">
                    <div style="font-size:0.9rem;opacity:0.7;text-transform:uppercase;
                                letter-spacing:2px;">Predicted Class</div>
                    <div style="font-size:2.5rem;font-weight:700;color:{color};
                                margin:0.5rem 0;">{pred_class.replace("_", " ")}</div>
                    <div style="font-size:1.2rem;opacity:0.8;">
                        Confidence: {confidence:.1f}%
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("### Class Probabilities")
            proba_df = pd.DataFrame({
                "Class": CLASS_NAMES,
                "Probability": pred_proba,
            }).sort_values("Probability", ascending=True)
            fig_proba = px.bar(
                proba_df, x="Probability", y="Class", orientation="h",
                color="Class", color_discrete_map=CLASS_COLORS,
                text=proba_df["Probability"].apply(lambda v: f"{v * 100:.1f}%"),
            )
            fig_proba.update_layout(
                showlegend=False, height=300,
                xaxis_range=[0, 1], xaxis_title="Probability",
                yaxis_title="", margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_proba, use_container_width=True)

            st.markdown("### 🔬 SHAP Explanation — Why This Prediction?")
            shap_raw = explainer.shap_values(x_single)
            if isinstance(shap_raw, np.ndarray) and shap_raw.ndim == 3:
                sv = shap_raw[0, :, pred_label]
            else:
                sv = np.array(shap_raw[pred_label][0])

            base_values = explainer.expected_value
            bv = (
                float(base_values[pred_label])
                if hasattr(base_values, "__len__")
                else float(base_values)
            )

            explanation = shap.Explanation(
                values=sv,
                base_values=bv,
                data=x_single[0],
                feature_names=FEATURES,
            )
            fig_wf, _ = plt.subplots(figsize=(10, 6))
            shap.plots.waterfall(explanation, max_display=10, show=False)
            plt.tight_layout()
            st.pyplot(plt.gcf(), use_container_width=True)
            plt.close("all")

            st.markdown("### 📌 Top Contributing Factors")
            contributions = sorted(
                [
                    (FEATURES[i], x_single[0, i], sv[i])
                    for i in range(len(FEATURES))
                ],
                key=lambda t: abs(t[2]),
                reverse=True,
            )[:5]
            for feat, val, shap_val in contributions:
                arrow = "📈" if shap_val > 0 else "📉"
                direction = "increases" if shap_val > 0 else "decreases"
                st.markdown(
                    f"- {arrow} **`{feat}`** = `{val:.3f}` → {direction} probability"
                    f" of *{pred_class}* (SHAP: {shap_val:+.3f})"
                )


def render_model_insights(model, X_train, X_test, y_train, y_test):
    st.markdown("## 📈 Model Insights & Performance")

    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 Confusion Matrix",
        "🏆 Feature Importance",
        "🔬 SHAP Summary",
        "🔁 Cross-Validation",
    ])

    with tab1:
        metrics = cached_metrics(model, X_test, y_test)
        cm = metrics["confusion_matrix"]
        fig_cm = go.Figure(data=go.Heatmap(
            z=cm,
            x=CLASS_NAMES,
            y=CLASS_NAMES,
            colorscale="Cividis",
            text=cm,
            texttemplate="%{text}",
            hoverongaps=False,
        ))
        fig_cm.update_layout(
            title="Confusion Matrix (Test Set, n=240)",
            xaxis_title="Predicted",
            yaxis_title="Actual",
            height=500,
        )
        st.plotly_chart(fig_cm, use_container_width=True)

        report_df = pd.DataFrame(metrics["classification_report"]).T.round(3)
        st.markdown("### Classification Report")
        st.dataframe(report_df, use_container_width=True)

    with tab2:
        metrics = cached_metrics(model, X_test, y_test)
        importances = metrics["feature_importances"][:15]
        imp_df = pd.DataFrame(importances, columns=["Feature", "Importance"])
        fig_imp = px.bar(
            imp_df, x="Importance", y="Feature", orientation="h",
            color="Importance", color_continuous_scale="Cividis",
        )
        fig_imp.update_layout(
            yaxis={"categoryorder": "total ascending"},
            height=600,
            showlegend=False,
        )
        st.plotly_chart(fig_imp, use_container_width=True)
        st.caption("Top 15 features ranked by Random Forest importance (Gini).")

    with tab3:
        shap_t1, shap_t2, shap_t3 = st.tabs(
            ["All Classes", "Success Class", "Communication Timeout"]
        )
        with shap_t1:
            try:
                img = Image.open(SHAP_DIR / "07_shap_summary_bar.png")
                st.image(img, use_column_width=True)
            except FileNotFoundError:
                st.warning("Plot not found. Run ml_pipeline.py first.")
        with shap_t2:
            try:
                img = Image.open(SHAP_DIR / "08_shap_beeswarm_Success.png")
                st.image(img, use_column_width=True)
            except FileNotFoundError:
                st.warning("Plot not found. Run ml_pipeline.py first.")
        with shap_t3:
            try:
                img = Image.open(SHAP_DIR / "09_shap_beeswarm_CommTimeout.png")
                st.image(img, use_column_width=True)
            except FileNotFoundError:
                st.warning("Plot not found. Run ml_pipeline.py first.")

    with tab4:
        cv_scores = cached_cv_scores(X_train, y_train)
        fold_df = pd.DataFrame({
            "Fold": [f"Fold {i + 1}" for i in range(5)],
            "Accuracy": cv_scores,
        })
        fig_cv = px.bar(
            fold_df, x="Fold", y="Accuracy",
            text=fold_df["Accuracy"].apply(lambda v: f"{v:.4f}"),
            color_discrete_sequence=["#06b6d4"],
        )
        fig_cv.add_hline(
            y=cv_scores.mean(),
            line_dash="dash",
            annotation_text=f"Mean: {cv_scores.mean():.4f}",
            line_color="#f59e0b",
        )
        fig_cv.update_layout(yaxis_range=[0.95, 1.0], height=400)
        st.plotly_chart(fig_cv, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        col1.metric("Mean Accuracy", f"{cv_scores.mean():.4f}")
        col2.metric("Std Deviation", f"± {cv_scores.std():.4f}")
        col3.metric("Min / Max", f"{cv_scores.min():.4f} / {cv_scores.max():.4f}")


def render_ethics():
    st.markdown("## ⚖️ Ethics & Governance")
    st.caption("Responsible AI framework applied to EV charging diagnosis")

    # ── Section 1: AI Governance Framework ────────────────────────────────────
    st.markdown("### 🛡️ AI Governance Framework")
    gc1, gc2 = st.columns(2)

    with gc1:
        st.markdown("""
<div class="gov-card">
<strong>📜 Policy &amp; Regulation</strong>
<ul>
  <li>Comply with GDPR, EU AI Act (high-risk classification)</li>
  <li>Mandatory bias audits before production deployment</li>
</ul>
</div>
""", unsafe_allow_html=True)
        st.markdown("""
<div class="gov-card">
<strong>🔍 Auditing &amp; Monitoring</strong>
<ul>
  <li>Quarterly fairness audits on vendor/model distributions</li>
  <li>Maintain full model cards &amp; decision logs</li>
</ul>
</div>
""", unsafe_allow_html=True)

    with gc2:
        st.markdown("""
<div class="gov-card">
<strong>⚠️ Risk Management</strong>
<ul>
  <li>Failure misclassification flagged as HIGH risk for safety</li>
  <li>Threshold-tuning for safety-critical classes</li>
</ul>
</div>
""", unsafe_allow_html=True)
        st.markdown("""
<div class="gov-card">
<strong>👤 Human-in-the-Loop</strong>
<ul>
  <li>All borderline predictions (confidence 0.45–0.55) require human review</li>
  <li>Appeals mechanism for affected operators</li>
</ul>
</div>
""", unsafe_allow_html=True)

    st.divider()

    # ── Section 2: ART Framework ───────────────────────────────────────────────
    st.markdown("### 📊 ART — Accountability, Reliability, Transparency")
    art1, art2, art3 = st.columns(3)

    with art1:
        st.markdown("""
<div class="gov-card">
<strong>🎯 Accountability</strong>
<ul>
  <li>Model versioning with full training data lineage</li>
  <li>Audit logs for every prediction in production</li>
  <li>Clear ownership and escalation paths defined</li>
</ul>
</div>
""", unsafe_allow_html=True)

    with art2:
        st.markdown("""
<div class="gov-card">
<strong>🛡️ Reliability</strong>
<ul>
  <li>98.75% test accuracy on held-out set (n=240)</li>
  <li>5-fold CV ± 0.74% — stable across all splits</li>
  <li>Balanced class weights + stratified sampling</li>
</ul>
</div>
""", unsafe_allow_html=True)

    with art3:
        st.markdown("""
<div class="gov-card">
<strong>🔬 Transparency</strong>
<ul>
  <li>SHAP per-prediction explanations for every diagnosis</li>
  <li>Feature importance fully disclosed to operators</li>
  <li>Open methodology — fully reproducible pipeline</li>
</ul>
</div>
""", unsafe_allow_html=True)

    st.divider()

    # ── Section 3: Fairness Beyond EV ─────────────────────────────────────────
    st.markdown("### ⚖️ Fairness Analysis — Methodology Demo")
    st.caption(
        "This project also includes a separate fairness analysis on the "
        "Adult Income dataset to demonstrate disparity detection methodology."
    )

    fairness_img_path = PROJECT_ROOT / "approval_rate_comparison.png"
    try:
        img = Image.open(fairness_img_path)
        st.image(img, use_column_width=True)
    except FileNotFoundError:
        st.info("Run `python xai_assignment.py` to generate the fairness analysis chart.")

    st.markdown("""
**Method:** Demographic Parity (Statistical Parity Difference)

**Sensitive Attribute:** Gender (binary)

**Finding:** Logistic Regression on Adult Income Dataset shows approval-rate gap
by gender, illustrating why fairness audits matter even for non-EV models.
""")


# ── F: Main Router ─────────────────────────────────────────────────────────────

def main():
    df, encoders, model, X_train, X_test, y_train, y_test, explainer = load_pipeline()

    if section == "📊 Overview":
        render_overview(df, model, X_test, y_test)
    elif section == "🔍 Dataset Explorer":
        render_dataset_explorer(df)
    elif section == "⚡ Live Prediction":
        render_live_prediction(df, encoders, model, explainer)
    elif section == "📈 Model Insights":
        render_model_insights(model, X_train, X_test, y_train, y_test)
    elif section == "⚖️ Ethics & Governance":
        render_ethics()


if __name__ == "__main__":
    main()
