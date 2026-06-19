import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(page_title="Pump Fleet Health Monitor", layout="wide")

st.title("🛠️ Industrial Pump Fleet Degradation Agent")
st.markdown("Predict pump health, efficiency loss, and maintenance priority in real time.")

# -----------------------------
# INPUT SECTION
# -----------------------------
st.header("📥 Pump Input Data")

col1, col2 = st.columns(2)

with col1:
    tag = st.text_input("Pump Tag Number", "P-101")
    pump_type = st.selectbox("Pump Type", ["Centrifugal", "Positive Displacement"])
    flow_actual = st.number_input("Actual Flow (m³/hr)", value=120.0)
    flow_bep = st.number_input("BEP Flow (m³/hr)", value=150.0)
    head = st.number_input("Head (m)", value=40.0)
    power_kw = st.number_input("Shaft Power (kW)", value=55.0)

with col2:
    rpm = st.number_input("Speed (RPM)", value=2900)
    density = st.number_input("Fluid Density (kg/m³)", value=1000.0)
    vibration = st.number_input("Vibration RMS (mm/s)", value=3.2)
    baseline_vibration = st.number_input("Baseline Vibration (mm/s)", value=2.0)
    baseline_eff = st.number_input("Baseline Efficiency (%)", value=78.0)

# -----------------------------
# CALCULATIONS
# -----------------------------
st.header("⚙️ Health Assessment")

g = 9.81
Q = flow_actual / 3600  # m3/s

hydraulic_power = density * g * Q * head
efficiency = (hydraulic_power / (power_kw * 1000)) * 100

eff_deficit = baseline_eff - efficiency
bep_ratio = flow_actual / flow_bep

# ISO-like vibration zoning (simplified)
if vibration < 2.8:
    iso_zone = "A/B (Good)"
elif vibration < 4.5:
    iso_zone = "C (Alert)"
else:
    iso_zone = "D (Critical)"

# trend (simplified assumption)
trend = vibration - baseline_vibration
days_to_critical = None
if trend > 0:
    days_to_critical = (6.0 - vibration) / trend  # assume zone D ~6 mm/s

# bearing risk heuristic
bearing_risk = "Low"
if vibration > 4.5 or eff_deficit > 10:
    bearing_risk = "High"
elif vibration > 3.5 or eff_deficit > 5:
    bearing_risk = "Medium"

# overall score
score = 100 - (eff_deficit * 2 + vibration * 5)
score = max(0, min(100, score))

if score > 80:
    priority = "LOW"
elif score > 60:
    priority = "MEDIUM"
else:
    priority = "HIGH"

status = "OK"
if eff_deficit > 10 or vibration > 4.5:
    status = "CRITICAL"
elif eff_deficit > 5:
    status = "WARNING"

# -----------------------------
# OUTPUT CARD
# -----------------------------
st.subheader("📊 Pump Health Card")

st.code(f"""
PUMP: {tag} | TYPE: {pump_type}

Operating Point:
- BEP Ratio: {bep_ratio:.2f}
- Status: {status}

Hydraulic Efficiency:
- Current: {efficiency:.2f}%
- Deficit: {eff_deficit:.2f}%

Vibration:
- RMS: {vibration:.2f} mm/s
- ISO Zone: {iso_zone}
- Trend: {trend:.2f} mm/s above baseline

Bearing Risk: {bearing_risk}

Remaining Useful Life (est.):
- Days to critical: {days_to_critical if days_to_critical else "Stable"}

Overall Health Score: {score:.1f}/100
Priority: {priority}
""")

# -----------------------------
# MAINTENANCE RECOMMENDATION
# -----------------------------
st.subheader("🧰 Maintenance Recommendation")

if priority == "HIGH":
    st.error("🔴 Immediate Action Required: Inspect pump, bearings, and alignment.")
    st.markdown("""
    - Check misalignment & coupling
    - Inspect bearings (possible replacement)
    - Verify cavitation conditions
    - Schedule shutdown ASAP
    """)
elif priority == "MEDIUM":
    st.warning("🟠 Plan maintenance in next window.")
    st.markdown("""
    - Monitor vibration trend closely
    - Inspect seals and lubrication
    - Balance impeller if needed
    """)
else:
    st.success("🟢 Pump operating within acceptable limits.")

st.caption("Note: Predictions are simplified and should be validated with real vibration spectrum analysis.")