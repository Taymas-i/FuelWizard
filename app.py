import streamlit as st
import pandas as pd

st.set_page_config(
    page_title= "FuelWizard",
    page_icon = "⛽🚗",
    layout="centered"
)

@st.cache_data
def load_data():
    df = pd.read_csv('app_database_final.csv')
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("'app_database_final.csv' not found. Please ensure the file is in the correct directory.")
    st.stop()

# --- HEADER ---
st.title("⛽🚗 FuelWizard - Car Fuel")
st.markdown("### How much fuel does your car consume? (Real Data)")
st.info("💡 Based on factory data for Volkswagen and Opel models.")
st.divider()

# --- SELECTION SECTION ---
col1, col2 = st.columns(2)

with col1:
    mark_list = sorted(df['Marka'].unique())
    selected_mark = st.selectbox("Select Car Brand:", mark_list)

    df_mark = df[df['Marka'] == selected_mark]

    model_list = sorted(df_mark['Model'].unique())
    selected_model = st.selectbox("Select Car Model:", model_list)

    df_model = df_mark[df_mark['Model'] == selected_model]

with col2:
    # Creating a display string for Body Type + Year
    df_model['kasa_gosterim'] = df_model['Kasa'] + " (" + df_model['Yil'].astype(str) + ")"

    kasa_list = sorted(df_model['kasa_gosterim'].unique())
    selection_kasa = st.selectbox("Select Body Type & Year:", kasa_list)

    df_kasa = df_model[df_model['kasa_gosterim'] == selection_kasa]

    # Creating display string for Engine
    df_kasa['Motor_Gosterim'] = df_kasa['Motor'] + " (" + df_kasa['Guc_HP'].astype(str) + " HP - " + df_kasa['Yakit_Tipi'] + ")"
    motor_list = sorted(df_kasa['Motor_Gosterim'].unique())
    selected_motor = st.selectbox("Select Engine Type:", motor_list)

# Get selected car data
secilen_araba = df_kasa[df_kasa['Motor_Gosterim'] == selected_motor].iloc[0]
st.divider()

# --- CAR INFO DISPLAY ---
st.subheader(f"🚗 {selected_mark} {selected_model}")
st.caption(f"{secilen_araba['Kasa']} | {secilen_araba['Yakit_Tipi']} | {int(secilen_araba['Guc_HP'])} HP")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Fuel Tank", f"{int(secilen_araba['Depo'])} Lt")
k2.metric("Max Speed", f"{int(secilen_araba['Max_Hiz'])} km/h")
k3.metric("Avg. Consumption", f"{secilen_araba['Tuketim_Ortalama']} Lt")
k4.metric("City Consumption", f"{secilen_araba['Tuketim_Sehir_Ici']} Lt")

st.divider()

# --- COST & MILEAGE CALCULATION (GÜNCELLENEN KISIM) ---
st.markdown("### 💸 Cost & Mileage Calculation")

# 1. Inputs Row
c1, c2, c3 = st.columns(3)

with c1:
    g_d_cost = st.number_input("Fuel Price (TL):", value=42.0, step=0.1)
with c2:
    distance = st.number_input("Distance (km):", value=100.0, step=10.0)
with c3:
    driving_type = st.selectbox("Driving Mode:", ["Mixed", "City", "Highway"])

# 2. Odometer Slider (New Feature)
st.write("") # Spacer
odometer = st.slider(
    "Car Odometer / Mileage (km):", 
    min_value=0, 
    max_value=500000, 
    value=0, 
    step=10000,
    help="Engines lose efficiency over time. Higher mileage means slightly higher fuel consumption."
)

# --- LOGIC ENGINE ---

# A) Determine Base Factory Consumption
if driving_type == "City":
    base_consumption = secilen_araba['Tuketim_Sehir_Ici']
elif driving_type == "Highway":
    base_consumption = secilen_araba['Tuketim_Sehir_Disi']
else:
    base_consumption = secilen_araba['Tuketim_Ortalama']

# B) Calculate Wear & Tear Factor
wear_factor = 0.0
condition_msg = "Factory Condition (Like New)"

if odometer > 200000:
    wear_factor = 0.15 # 15% increase
    condition_msg = "High Mileage (+15% Consumption)"
elif odometer > 100000:
    wear_factor = 0.10 # 10% increase
    condition_msg = "Medium Mileage (+10% Consumption)"
elif odometer > 50000:
    wear_factor = 0.05 # 5% increase
    condition_msg = "Low Mileage (+5% Consumption)"

# C) Final Adjusted Consumption
adjusted_consumption = base_consumption * (1 + wear_factor)

# D) Cost Math
total_liters = (distance / 100) * adjusted_consumption
total_cost = total_liters * g_d_cost

# --- FINAL DISPLAY ---
st.divider()

# Result Cards
m1, m2, m3 = st.columns(3)

with m1:
    st.metric(label="Factory Data", value=f"{base_consumption} Lt")
    st.caption("Original value")

with m2:
    # If there is wear, show it in red (inverse)
    color_delta = "off" if wear_factor == 0 else "inverse"
    st.metric(
        label="Estimated (Real)", 
        value=f"{adjusted_consumption:.1f} Lt", 
        delta=f"{int(wear_factor*100)}% Wear", 
        delta_color="inverse"
    )
    st.caption(condition_msg)

with m3:
    st.metric(label=f"Cost for {int(distance)} km", value=f"{total_cost:.2f} TL")

# Summary Text
st.info(f"💡 **Analysis:** This car consumes **{base_consumption} Lt** by factory standards. Due to mileage ({odometer:,} km), it is estimated to consume **{adjusted_consumption:.1f} Lt** per 100km.")

if st.button("Reset Calculation"):
    st.rerun()
