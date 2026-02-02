import streamlit as st
import math
import plotly.graph_objects as go
from fpdf import FPDF
import base64

# --- LÓGICA DE CÁLCULO ---
def calcular_factura_rd(tipo, kwh, kw_demanda=0):
    cargos_fijos = {"BTS1": 137.25, "BTS2": 245.50, "BTD": 650.00, "MTD": 1250.00}
    if tipo == "BTS1":
        if kwh <= 200: energia = kwh * 6.05
        elif kwh <= 301: energia = (200 * 6.05) + ((kwh - 200) * 8.59)
        else: energia = (200 * 7.35) + (100 * 10.22) + ((kwh - 300) * 14.15)
        return energia + cargos_fijos["BTS1"]
    elif tipo == "BTS2":
        return (kwh * 12.85) + cargos_fijos["BTS2"]
    elif tipo in ["BTD", "MTD"]:
        precio_kwh = 10.50 if tipo == "MTD" else 11.85
        return (kwh * precio_kwh) + (kw_demanda * 475.00) + cargos_fijos[tipo]

# --- GENERACIÓN DE PDF ---
def crear_pdf(datos):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, "PROPUESTA TÉCNICA SOLAR RD", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("Arial", '', 12)
    for clave, valor in datos.items():
        pdf.cell(200, 10, f"{clave}: {valor}", ln=True)
    
    pdf.ln(10)
    pdf.set_font("Arial", 'I', 10)
    pdf.multi_cell(0, 10, "Nota: Esta cotización es preliminar y está sujeta a inspección física del lugar de instalación y disponibilidad de equipos.")
    
    return pdf.output(dest='S').encode('latin-1')

# --- INTERFAZ STREAMLIT ---
st.set_page_config(page_title="Solar Pro RD", page_icon="☀️")
st.title("☀️ Solar Pro RD: App de Ventas")

with st.sidebar:
    tasa_cambio = st.number_input("Tasa USD/DOP", value=61.20)
    hsp = st.slider("Horas Solares (HSP)", 4.0, 6.0, 5.15)

# Datos de entrada
cliente = st.text_input("Nombre del Cliente", "Juan Pérez")
col1, col2 = st.columns(2)
with col1:
    tarifa_sel = st.selectbox("Tarifa", ["BTS1", "BTS2", "BTD", "MTD"])
    consumo_mes = st.number_input("Consumo (kWh)", value=500)
with col2:
    modalidad = st.radio("Sistema", ["Medición Neta", "Baterías"])
    demanda_kw = st.number_input("Demanda (kW)", value=0.0) if tarifa_sel in ["BTD", "MTD"] else 0

if st.button("ANALIZAR Y GENERAR"):
    # Cálculos
    w_panel = 550 if tarifa_sel in ["BTD", "MTD"] else 455
    costo_w = 1.15 if modalidad == "Medición Neta" else 2.00
    potencia = (consumo_mes / 30 / (hsp * 0.78)) * 1.10
    num_p = math.ceil((potencia * 1000) / w_panel)
    p_final = (num_p * w_panel) / 1000
    inversion = p_final * 1000 * costo_w * tasa_cambio
    factura = calcular_factura_rd(tarifa_sel, consumo_mes, demanda_kw)
    roi = inversion / (factura * 12)

    # Gráfica
    fig = go.Figure(data=[
        go.Bar(name='Actual', x=['Mensual', 'Anual'], y=[factura, factura*12], marker_color='#ef5350'),
        go.Bar(name='Solar', x=['Mensual', 'Anual'], y=[factura*0.05, (factura*0.05)*12], marker_color='#66bb6a')
    ])
    st.plotly_chart(fig)

    # Botón PDF
    datos_pdf = {
        "Cliente": cliente,
        "Tarifa": tarifa_sel,
        "Paneles": f"{num_p} unidades de {w_panel}W",
        "Potencia Total": f"{p_final:.2f} kWp",
        "Inversión": f"RD$ {inversion:,.2f}",
        "Ahorro Mensual": f"RD$ {factura:,.2f}",
        "Crédito Fiscal (40%)": f"RD$ {inversion*0.4:,.2f}",
        "Retorno Estimado": f"{roi:.1f} años"
    }
    
    pdf_bytes = crear_pdf(datos_pdf)
    st.download_button(
        label="📩 Descargar Cotización PDF",
        data=pdf_bytes,
        file_name=f"Cotizacion_{cliente}.pdf",
        mime="application/pdf"

    )
