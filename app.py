import streamlit as st
import pandas as pd
import numpy as np
from scipy.stats import poisson

# --- CONFIGURAZIONE INTERFACCIA ---
st.set_page_config(page_title="AI Football Predictor", layout="wide")

# --- FUNZIONI CORE ---

def calcola_probabilita(l_home, l_away):
    """Calcola 1X2, Under/Over e Goal usando Poisson"""
    p1, pX, p2 = 0, 0, 0
    p_under = 0
    p_goal = 0
    
    for i in range(10): # Gol Casa
        for j in range(10): # Gol Trasferta
            prob = poisson.pmf(i, l_home) * poisson.pmf(j, l_away)
            
            # 1X2
            if i > j: p1 += prob
            elif i == j: pX += prob
            else: p2 += prob
            
            # Under 2.5
            if (i + j) < 2.5: p_under += prob
            
            # Goal (Entrambe segnano)
            if i > 0 and j > 0: p_goal += prob
            
    return {
        '1': p1*100, 'X': pX*100, '2': p2*100,
        'Under': p_under*100, 'Over': (1-p_under)*100,
        'Goal': p_goal*100, 'NoGoal': (1-p_goal)*100
    }

# --- SIDEBAR: INPUT DATI ---
st.sidebar.header("⚙️ Parametri Match")
home = st.sidebar.text_input("Squadra Casa", "Inter")
away = st.sidebar.text_input("Squadra Trasferta", "Juventus")

st.sidebar.subheader("📊 Dati xG (Media Stagionale)")
xg_fatti_home = st.sidebar.slider(f"xG Fatti {home}", 0.5, 3.0, 1.8)
xg_subiti_away = st.sidebar.slider(f"xG Subiti {away}", 0.5, 3.0, 1.2)

st.sidebar.subheader("🎫 Quote Bookmaker")
q1 = st.sidebar.number_input("Quota 1", value=2.10)
qX = st.sidebar.number_input("Quota X", value=3.40)
q2 = st.sidebar.number_input("Quota 2", value=3.60)
qOver = st.sidebar.number_input("Quota Over 2.5", value=1.90)

# --- MAIN PAGE ---
st.title("⚽ AI Football Predictor & Value Finder")
st.info(f"Analisi basata sul modello di Poisson applicato agli Expected Goals (xG) per **{home} vs {away}**")

# Calcolo Lambda (Semplificato: media tra attacco casa e difesa trasferta)
l_home = (xg_fatti_home + xg_subiti_away) / 2
l_away = 1.2 # Valore base per la trasferta (personalizzabile)

res = calcola_probabilita(l_home, l_away)

# --- VISUALIZZAZIONE RISULTATI ---
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Vittoria Casa (1)", f"{res['1']:.1f}%")
    val_1 = (res['1'] * q1) / 100
    st.write(f"Valore: **{val_1:.2f}**")

with col2:
    st.metric("Pareggio (X)", f"{res['X']:.1f}%")
    val_X = (res['X'] * qX) / 100
    st.write(f"Valore: **{val_X:.2f}**")

with col3:
    st.metric("Vittoria Trasferta (2)", f"{res['2']:.1f}%")
    val_2 = (res['2'] * q2) / 100
    st.write(f"Valore: **{val_2:.2f}**")

st.divider()

# --- ANALISI VALORE E CONSIGLIO ---
st.subheader("🎯 Miglior Opportunità")
mercati = {
    '1': (res['1'], q1), 
    'X': (res['X'], qX), 
    '2': (res['2'], q2), 
    'Over 2.5': (res['Over'], qOver)
}

best_val = 0
best_m = ""

for m, (p, q) in mercati.items():
    v = (p * q) / 100
    if v > best_val:
        best_val = v
        best_m = m

if best_val > 1.10:
    st.success(f"CONSIGLIO: Punta su **{best_m}**. Il valore atteso è del {int((best_val-1)*100)}% superiore alla media!")
else:
    st.warning("Nessun valore 'sicuro' trovato. Le quote sono allineate alle probabilità.")

# --- GRAFICO PROBABILITÀ ---
chart_data = pd.DataFrame({
    'Esito': ['1', 'X', '2', 'Over', 'Goal'],
    'Probabilità %': [res['1'], res['X'], res['2'], res['Over'], res['Goal']]
})
st.bar_chart(chart_data, x='Esito', y='Probabilità %')