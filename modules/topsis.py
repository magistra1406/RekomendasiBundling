"""
TOPSIS (Technique for Order Preference by Similarity to Ideal Solution) Module
Menangani ranking multi-kriteria
"""

import numpy as np
import pandas as pd
import streamlit as st


def topsis_scores_from_matrix(M, weights, impacts):
    """
    Hitung skor TOPSIS dari decision matrix
    
    Args:
        M: Decision matrix (numpy array)
        weights: Array bobot kriteria
        impacts: List impact ('+' untuk benefit, '-' untuk cost)
    
    Returns:
        scores: Array skor TOPSIS (0-1, higher is better)
    """
    M = M.astype(float).copy()
    w = np.array(weights, dtype=float)
    
    # Normalisasi bobot
    if w.sum() <= 0:
        w = np.ones_like(w)
    w = w / w.sum()
    
    # Normalisasi decision matrix
    denom = np.sqrt((M ** 2).sum(axis=0))
    denom = np.where(denom == 0, 1.0, denom)
    norm = M / denom
    
    # Weighted normalized matrix
    weighted = norm * w
    
    # Ideal solutions
    ideal_pos = np.array([
        weighted[:, i].max() if impacts[i] == '+' else weighted[:, i].min()
        for i in range(weighted.shape[1])
    ])
    
    ideal_neg = np.array([
        weighted[:, i].min() if impacts[i] == '+' else weighted[:, i].max()
        for i in range(weighted.shape[1])
    ])
    
    # Distance to ideal solutions
    dist_pos = np.sqrt(((weighted - ideal_pos) ** 2).sum(axis=1))
    dist_neg = np.sqrt(((weighted - ideal_neg) ** 2).sum(axis=1))
    
    # TOPSIS score
    score = dist_neg / (dist_pos + dist_neg + 1e-12)
    
    return score


def apply_topsis_ranking(df_bundles, ahp_weights, criteria_cols=None, impacts=None):
    """
    Terapkan ranking TOPSIS pada dataframe bundling
    
    Args:
        df_bundles: DataFrame bundling
        ahp_weights: Array bobot AHP
        criteria_cols: List kolom kriteria (default: auto-detect)
        impacts: List impact per kriteria (default: all '+')
    
    Returns:
        df_ranked: DataFrame dengan kolom Topsis_Score dan Rank
    """
    if df_bundles is None or df_bundles.empty:
        st.error("Tidak ada bundling untuk di-rank")
        return None
    
    # Default criteria columns
    if criteria_cols is None:
        criteria_cols = ['Category_Support', 'Category_Confidence', 'Category_Lift', 'Total_Margin']
    
    # Default impacts (all benefit)
    if impacts is None:
        impacts = ['+'] * len(criteria_cols)
    
    # Extract decision matrix
    decision_matrix = df_bundles[criteria_cols].values
    
    # Validasi weights
    if ahp_weights is not None and len(ahp_weights) == len(criteria_cols):
        weights = np.array(ahp_weights)
        st.info(f"🎯 Menggunakan bobot AHP: " + 
                ", ".join([f"{c}={w:.2%}" for c, w in zip(criteria_cols, weights)]))
    else:
        # Default equal weights
        weights = np.ones(len(criteria_cols)) / len(criteria_cols)
        st.warning(f"⚠️ Menggunakan bobot equal: {weights[0]:.2%} per kriteria")
    
    try:
        # Calculate TOPSIS scores
        scores = topsis_scores_from_matrix(decision_matrix, weights, impacts)
        
        # Add to dataframe
        df_ranked = df_bundles.copy()
        df_ranked['Topsis_Score'] = scores
        df_ranked['Rank'] = df_ranked['Topsis_Score'].rank(ascending=False, method='min').astype(int)
        df_ranked = df_ranked.sort_values('Rank')
        
        st.success(f"✅ Ranking selesai! Top score: {df_ranked['Topsis_Score'].max():.4f}")
        
        return df_ranked
        
    except Exception as e:
        st.error(f"❌ TOPSIS gagal: {e}")
        import traceback
        st.code(traceback.format_exc())
        return None


def display_topsis_summary(df_ranked):
    """
    Tampilkan summary statistik hasil TOPSIS
    
    Args:
        df_ranked: DataFrame hasil ranking
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Bundling", len(df_ranked))
    
    with col2:
        st.metric("Avg TOPSIS Score", f"{df_ranked['Topsis_Score'].mean():.3f}")
    
    with col3:
        st.metric("Top Score", f"{df_ranked['Topsis_Score'].max():.3f}")
    
    with col4:
        if 'Total_Margin' in df_ranked.columns:
            st.metric("Avg Margin", f"Rp {df_ranked['Total_Margin'].mean():,.0f}")
