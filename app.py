import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io

# ------------------- APP CONFIG -------------------
st.set_page_config(
    page_title="🔧 Gear & Pulley Calculator - Made by Khubaib",
    page_icon="⚙️",
    layout="wide"
)

st.title("🔧 Gear Ratio & Pulley RPM Calculator")
st.markdown("**👨‍💻 Made by Khubaib Salman**")
st.write(
    "This app calculates gear ratios, torque, mating gear teeth, "
    "and pulley-driven RPMs for mechanical systems."
)

# ------------------- SELECT MODE -------------------
mode = st.sidebar.radio(
    "Choose Calculation Mode",
    ["⚙️ Gear Ratio (using RPMs)", "🌀 Pulley Output RPM (using Diameters)"]
)

# ------------------- GEAR MODE -------------------
if mode == "⚙️ Gear Ratio (using RPMs)":
    st.sidebar.header("⚙️ Input Parameters")

    motor_rpm = st.sidebar.number_input("Motor RPM", min_value=1, value=3000, step=100)
    desired_rpm = st.sidebar.number_input("Desired Output RPM", min_value=1, value=500, step=10)
    motor_torque = st.sidebar.number_input("Motor Torque (Nm)", min_value=0.0, value=0.5, step=0.1)
    gear1_teeth = st.sidebar.number_input("Gear 1 Teeth (Driving Gear)", min_value=1, value=20, step=1)

    export_format = st.sidebar.selectbox("Export Results As", ["None", "PDF", "CSV"])

    # Calculations
    gear_ratio = round(motor_rpm / desired_rpm, 3)
    output_torque = round(motor_torque * gear_ratio, 3)
    gear2_teeth = int(round(gear1_teeth * gear_ratio))

    multi_stage = []
    if gear_ratio > 5:
        stages = int(np.ceil(np.log(gear_ratio) / np.log(3)))
        for i in range(1, stages + 1):
            stage_ratio = gear_ratio ** (1 / stages)
            multi_stage.append(round(stage_ratio, 3))

    # Results
    st.subheader("📊 Gear Results")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Required Gear Ratio", gear_ratio)
        st.metric("Output Torque (Nm)", output_torque)
    with col2:
        st.metric("Mating Gear Teeth (Gear 2)", gear2_teeth)
    if multi_stage:
        st.write("🔄 Suggested Multi-Stage Ratios:", multi_stage)

    # Graph
    st.subheader("📈 Speed vs Torque Visualization")
    speeds = np.linspace(desired_rpm, motor_rpm, 50)
    torques = motor_torque * (motor_rpm / speeds)
    plt.figure(figsize=(6, 4))
    plt.plot(speeds, torques, label="Torque vs Speed")
    plt.xlabel("Speed (RPM)")
    plt.ylabel("Torque (Nm)")
    plt.title("Speed vs Torque")
    plt.grid(True)
    plt.legend()
    st.pyplot(plt)

    # Export
    if export_format == "PDF":
        pdf_buffer = io.BytesIO()
        c = canvas.Canvas(pdf_buffer, pagesize=letter)
        c.drawString(100, 750, "Gear Ratio & Torque Calculator Results (Made by Khubaib Salman)")
        c.drawString(100, 720, f"Motor RPM: {motor_rpm}")
        c.drawString(100, 700, f"Desired Output RPM: {desired_rpm}")
        c.drawString(100, 680, f"Motor Torque: {motor_torque} Nm")
        c.drawString(100, 660, f"Required Gear Ratio: {gear_ratio}")
        c.drawString(100, 640, f"Output Torque: {output_torque} Nm")
        c.drawString(100, 620, f"Gear 1 Teeth: {gear1_teeth}")
        c.drawString(100, 600, f"Mating Gear Teeth (Gear 2): {gear2_teeth}")
        if multi_stage:
            c.drawString(100, 580, f"Multi-Stage Ratios: {multi_stage}")
        c.save()

        st.download_button(
            label="⬇️ Download PDF",
            data=pdf_buffer.getvalue(),
            file_name="gear_calculator_results.pdf",
            mime="application/pdf"
        )

    elif export_format == "CSV":
        df = pd.DataFrame({
            "Motor RPM": [motor_rpm],
            "Desired RPM": [desired_rpm],
            "Gear Ratio": [gear_ratio],
            "Motor Torque (Nm)": [motor_torque],
            "Output Torque (Nm)": [output_torque],
            "Gear1 Teeth": [gear1_teeth],
            "Gear2 Teeth (calculated)": [gear2_teeth]
        })
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download CSV",
            data=csv_data,
            file_name="gear_calculator_results.csv",
            mime="text/csv"
        )

# ------------------- PULLEY MODE -------------------
elif mode == "🌀 Pulley Output RPM (using Diameters)":
    st.sidebar.header("🌀 Pulley Inputs")

    motor_rpm = st.sidebar.number_input("Motor RPM", min_value=1, value=1500, step=50)
    driver_dia = st.sidebar.number_input("Driver Pulley Diameter (mm)", min_value=1.0, value=100.0, step=1.0)
    driven_dia = st.sidebar.number_input("Driven Pulley Diameter (mm)", min_value=1.0, value=200.0, step=1.0)

    # Pulley RPM Calculation
    output_rpm = round(motor_rpm * (driver_dia / driven_dia), 2)

    # Results
    st.subheader("📊 Pulley Results")
    st.metric("Calculated Output RPM", output_rpm)

    # Graph
    st.subheader("📈 RPM Comparison")
    labels = ["Motor RPM", "Output RPM"]
    values = [motor_rpm, output_rpm]
    plt.figure(figsize=(5, 4))
    plt.bar(labels, values, color=["skyblue", "orange"])
    plt.ylabel("RPM")
    plt.title("Motor vs Output RPM")
    st.pyplot(plt)
