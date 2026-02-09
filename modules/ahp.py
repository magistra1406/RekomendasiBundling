"""
AHP (Analytic Hierarchy Process) Module
Menangani perhitungan bobot dan konsistensi AHP
"""

import numpy as np
import streamlit as st
from config import AHP_SCALE_OPTIONS, RI_VALUES


def calculate_ahp_weights(pairwise_matrix):
    """
    Hitung bobot AHP dari matriks perbandingan berpasangan
    
    Args:
        pairwise_matrix: numpy array (n x n) matriks perbandingan
    
    Returns:
        weights: array bobot ternormalisasi
        CR: Consistency Ratio
        lambda_max: Eigenvalue maksimum
    """
    n = pairwise_matrix.shape[0]
    
    # Geometric mean method
    geometric_means = np.prod(pairwise_matrix, axis=1) ** (1/n)
    weights = geometric_means / geometric_means.sum()
    
    # Consistency check
    weighted_sum = pairwise_matrix @ weights
    lambda_max = (weighted_sum / weights).mean()
    
    # Consistency Index
    CI = (lambda_max - n) / (n - 1) if n > 1 else 0
    
    # Random Index
    RI = RI_VALUES.get(n, 1.49)
    
    # Consistency Ratio
    CR = CI / RI if RI > 0 else 0
    
    return weights, CR, lambda_max


def create_pairwise_matrix_ui(criteria_names, section_title):
    """
    Buat UI untuk input matriks perbandingan berpasangan
    
    Args:
        criteria_names: list nama kriteria
        section_title: judul section
    
    Returns:
        matrix: numpy array matriks perbandingan
    """
    st.subheader(section_title)
    
    n = len(criteria_names)
    matrix = np.ones((n, n))
    
    st.write("**Petunjuk:** Bandingkan setiap pasangan kriteria (baris lebih penting dari kolom?)")
    
    for i in range(n):
        for j in range(i+1, n):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                key = f"{section_title}_{i}_{j}"
                selected = st.select_slider(
                    f"**{criteria_names[i]}** vs **{criteria_names[j]}**",
                    options=list(AHP_SCALE_OPTIONS.keys()),
                    value="1 - Sama penting",
                    key=key
                )
                
                value = AHP_SCALE_OPTIONS[selected]
                matrix[i, j] = value
                matrix[j, i] = 1.0 / value if value != 0 else 1.0
    
    return matrix


def display_ahp_weights(weights, criteria_names, cr=None):
    """
    Tampilkan hasil bobot AHP dalam format table
    
    Args:
        weights: array bobot
        criteria_names: list nama kriteria
        cr: Consistency Ratio (optional)
    """
    import pandas as pd
    
    weights_df = pd.DataFrame({
        'Kriteria': criteria_names,
        'Bobot': weights,
        'Persen (%)': np.round(weights * 100, 2)
    })
    
    st.table(weights_df)
    
    if cr is not None:
        consistency_color = "🟢" if cr < 0.1 else "🟡"
        consistency_text = "BAIK" if cr < 0.1 else "KURANG"
        
        st.caption(f"{consistency_color} Consistency Ratio: {cr:.4f} - {consistency_text}")
        
        if cr >= 0.1:
            st.warning("⚠️ Konsistensi kurang baik (CR ≥ 0.1). Pertimbangkan untuk meninjau kembali perbandingan.")


def get_default_weights():
    """Ambil default weights dari config"""
    from config import DEFAULT_AHP_WEIGHTS_BUNDLING
    return np.array(DEFAULT_AHP_WEIGHTS_BUNDLING)
