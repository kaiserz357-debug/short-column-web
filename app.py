import streamlit as st
import matplotlib.pyplot as plt
import numpy as np

# ตั้งค่าหน้าเว็บ
st.set_page_config(page_title="Short Column Design", layout="centered")

st.title("🏗️ Short Column Interaction Diagram")
st.subheader("Software Develop By Ardharn Ardharn 2026")

# --- ส่วนรับข้อมูล Input (Sidebar) ---
st.sidebar.header("--- Column Information ---")
b = st.sidebar.number_input("Width (b) - mm", value=300)
h = st.sidebar.number_input("Depth (h) - mm", value=500)
fc_ksc = st.sidebar.number_input("f'c (ksc)", value=240)
fy_ksc = st.sidebar.number_input("Fy (ksc)", value=4000)

st.sidebar.header("--- Load Cases (Mu, Pu) ---")
load_cases = []
for i in range(1, 5):
    col1, col2 = st.sidebar.columns(2)
    mu = col1.number_input(f"Mu {i} (Ton-m)", value=5.0 if i==1 else 0.0, key=f"mu{i}")
    pu = col2.number_input(f"Pu {i} (Ton)", value=150.0 if i==1 else 0.0, key=f"pu{i}")
    if mu != 0 or pu != 0:
        load_cases.append({'Mu': mu, 'Pu': pu})

# --- ส่วนคำนวณ ---
if st.button("คำนวณและแสดงกราฟ", type="primary"):
    # แปลงหน่วย
    fc_mpa = fc_ksc / 10.197
    fy_mpa = fy_ksc / 10.197
    KN_TO_TON = 1 / 9.80665
    
    fig, ax = plt.subplots(figsize=(10, 11))
    rho_list = [1.0, 2.0, 3.0, 4.0]
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

    for rho, color in zip(rho_list, colors):
        ag = b * h
        as_total = (rho / 100) * ag
        as_side = as_total / 2
        d_prime, d = 50, h - 50
        phi, alpha = 0.70, 0.80 
        beta1 = 0.85 if fc_mpa <= 28 else max(0.85 - 0.05 * (fc_mpa - 28) / 7, 0.65)
        
        p0 = (0.85 * fc_mpa * (ag - as_total) + fy_mpa * as_total) / 1000
        p_max = alpha * phi * p0 * KN_TO_TON
        
        m_plot, p_plot = [], []
        for c in np.linspace(0.01 * h, 4.0 * h, 800):
            a = min(beta1 * c, h)
            eps_s = 0.003 * (d - c) / c
            eps_s_prime = 0.003 * (c - d_prime) / c
            fs = np.clip(eps_s * 200000, -fy_mpa, fy_mpa)
            fs_p = np.clip(eps_s_prime * 200000, -fy_mpa, fy_mpa)
            
            cc = 0.85 * fc_mpa * a * b
            cs = as_side * (fs_p - 0.85 * fc_mpa)
            ts = as_side * fs
            
            pn = (cc + cs - ts) / 1000 * KN_TO_TON
            mn = (cc*(h/2-a/2) + cs*(h/2-d_prime) + ts*(d-h/2)) / 1e6 * KN_TO_TON
            m_plot.append(phi * mn)
            p_plot.append(min(phi * pn, p_max))
        
        ax.plot(m_plot, p_plot, label=f'Steel {rho}%', color=color, linewidth=2)

    # พล็อตจุด Load Cases
    for case in load_cases:
        ax.plot(case['Mu'], case['Pu'], 'ko', markersize=6)
        ax.text(case['Mu']+0.5, case['Pu']+1, f"({case['Mu']:.1f}, {case['Pu']:.1f})")

    ax.set_xlabel('$\phi M_n$ (Ton-m)')
    ax.set_ylabel('$\phi P_n$ (Ton)')
    ax.set_title(f"Interaction Diagram\nColumn {b}x{h} mm, f'c={fc_ksc} ksc")
    ax.grid(True, linestyle=':', alpha=0.5)
    ax.legend()
    st.pyplot(fig)
