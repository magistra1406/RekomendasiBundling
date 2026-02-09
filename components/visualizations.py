"""
Visualizations Component
Menangani semua grafik dan visualisasi data
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import streamlit as st
from config import CHART_COLORS, FIGURE_SIZE_LARGE, FIGURE_SIZE_MEDIUM


def plot_top_bundles_bar(df_bundles, top_n=10):
    """
    Plot bar chart untuk top N bundling
    
    Args:
        df_bundles: DataFrame bundling yang sudah di-rank
        top_n: Jumlah top bundling yang ditampilkan
    """
    if df_bundles is None or df_bundles.empty:
        st.warning("Tidak ada data untuk divisualisasikan")
        return
    
    st.markdown(f"### 📊 Visualisasi Top {top_n} Bundling")
    
    top_n_bundles = df_bundles.head(top_n).copy()
    
    # Buat label yang ringkas
    top_n_bundles['Bundle_Label'] = (
        top_n_bundles['Kategori_A'].str[:8] + ": " + 
        top_n_bundles['Produk_A'].str[:12] + 
        " × " + 
        top_n_bundles['Kategori_B'].str[:8] + ": " + 
        top_n_bundles['Produk_B'].str[:12]
    )
    
    fig, ax = plt.subplots(figsize=FIGURE_SIZE_LARGE)
    
    sns.barplot(
        data=top_n_bundles,
        y='Bundle_Label',
        x='Topsis_Score',
        palette=CHART_COLORS['palette'],
        ax=ax
    )
    
    ax.set_xlabel('Skor AHP-TOPSIS', fontsize=12)
    ax.set_ylabel('Bundling (Kategori: Produk)', fontsize=12)
    ax.set_title(f'Top {top_n} Rekomendasi Bundling Fast × Slow (Ranked)', 
                 fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    st.pyplot(fig)


def plot_strategy_distribution(df_bundles):
    """
    Plot distribusi strategi bundling (Fast×Slow vs Slow×Fast)
    
    Args:
        df_bundles: DataFrame bundling
    """
    if df_bundles is None or df_bundles.empty or 'Strategy' not in df_bundles.columns:
        return
    
    st.markdown("### 🎯 Distribusi Strategi Bundling")
    
    strategy_counts = df_bundles['Strategy'].value_counts()
    
    fig, ax = plt.subplots(figsize=FIGURE_SIZE_MEDIUM)
    
    strategy_counts.plot(
        kind='bar',
        ax=ax,
        color=[CHART_COLORS['primary'], CHART_COLORS['secondary']]
    )
    
    ax.set_title('Distribusi Fast × Slow vs Slow × Fast', fontsize=12)
    ax.set_xlabel('Strategi', fontsize=10)
    ax.set_ylabel('Jumlah', fontsize=10)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    
    plt.tight_layout()
    st.pyplot(fig)


def plot_metrics_heatmap(df_bundles, top_n=10):
    """
    Plot heatmap untuk metrics bundling
    
    Args:
        df_bundles: DataFrame bundling
        top_n: Jumlah bundling yang ditampilkan
    """
    if df_bundles is None or df_bundles.empty:
        return
    
    st.markdown(f"### 🔥 Heatmap Metrics Top {top_n} Bundling")
    
    top_bundles = df_bundles.head(top_n).copy()
    
    # Pilih metrics
    metrics_cols = ['Category_Support', 'Category_Confidence', 'Category_Lift', 'Total_Margin']
    metrics_cols = [c for c in metrics_cols if c in top_bundles.columns]
    
    if len(metrics_cols) == 0:
        return
    
    # Normalisasi untuk visualisasi
    metrics_data = top_bundles[metrics_cols].copy()
    
    # Normalize each column to 0-1 scale
    for col in metrics_data.columns:
        min_val = metrics_data[col].min()
        max_val = metrics_data[col].max()
        if max_val > min_val:
            metrics_data[col] = (metrics_data[col] - min_val) / (max_val - min_val)
    
    # Create bundle labels
    bundle_labels = [
        f"#{i+1}: {row['Produk_A'][:10]} × {row['Produk_B'][:10]}"
        for i, (_, row) in enumerate(top_bundles.iterrows())
    ]
    
    metrics_data.index = bundle_labels
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    sns.heatmap(
        metrics_data.T,
        annot=True,
        fmt='.2f',
        cmap='YlOrRd',
        ax=ax,
        cbar_kws={'label': 'Normalized Score'}
    )
    
    ax.set_title(f'Normalized Metrics Heatmap - Top {top_n} Bundling', fontsize=14, fontweight='bold')
    ax.set_xlabel('Bundling', fontsize=12)
    ax.set_ylabel('Metrics', fontsize=12)
    
    plt.tight_layout()
    st.pyplot(fig)


def display_category_pair_table(df_bundles, cat_pairs=None, top_n=10):
    """
    Tampilkan tabel top pasangan kategori dengan metrics
    
    Args:
        df_bundles: DataFrame bundling
        cat_pairs: DataFrame category pairs (opsional)
        top_n: Jumlah yang ditampilkan
    """
    if df_bundles is None or df_bundles.empty:
        return
    
    st.markdown(f"**Top {top_n} Pasangan Kategori (by count):**")
    
    # Hitung frekuensi pasangan kategori
    category_pair_counts = df_bundles.apply(
        lambda r: f"{r['Kategori_A']} × {r['Kategori_B']}", axis=1
    ).value_counts().head(top_n).reset_index()
    
    category_pair_counts.columns = ['Pasangan Kategori', 'Jumlah Bundling']
    
    # Tambahkan metrics dari cat_pairs jika ada
    if cat_pairs is not None:
        def get_metrics(pair_str):
            parts = pair_str.split(' × ')
            if len(parts) != 2:
                return None, None, None
            
            kat_a, kat_b = parts[0].strip(), parts[1].strip()
            
            match = cat_pairs[
                ((cat_pairs['Kategori_A'] == kat_a) & (cat_pairs['Kategori_B'] == kat_b)) |
                ((cat_pairs['Kategori_A'] == kat_b) & (cat_pairs['Kategori_B'] == kat_a))
            ]
            
            if not match.empty:
                return (
                    match.iloc[0]['support'],
                    match.iloc[0]['confidence'],
                    match.iloc[0]['lift']
                )
            return None, None, None
        
        category_pair_counts[['Support', 'Confidence', 'Lift']] = category_pair_counts['Pasangan Kategori'].apply(
            lambda x: pd.Series(get_metrics(x))
        )
        
        # Format display
        category_pair_counts['Support'] = category_pair_counts['Support'].apply(
            lambda x: f"{x:.1%}" if pd.notna(x) else "-"
        )
        category_pair_counts['Confidence'] = category_pair_counts['Confidence'].apply(
            lambda x: f"{x:.1%}" if pd.notna(x) else "-"
        )
        category_pair_counts['Lift'] = category_pair_counts['Lift'].apply(
            lambda x: f"{x:.2f}" if pd.notna(x) else "-"
        )
    
    st.dataframe(category_pair_counts, use_container_width=True, hide_index=True)
    
    # Penjelasan metrics
    st.caption("""
    📊 **Metrics:**  
    • **Support**: Seberapa sering pasangan ini muncul  
    • **Confidence**: Probabilitas beli B jika sudah beli A  
    • **Lift**: Korelasi positif (>1 = saling mendukung)
    """)


def display_summary_metrics(df_bundles):
    """
    Tampilkan summary metrics dalam bentuk metric cards
    
    Args:
        df_bundles: DataFrame bundling
    """
    if df_bundles is None or df_bundles.empty:
        return
    
    st.markdown("### 📈 Statistik Bundling")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Avg Support", f"{df_bundles['Category_Support'].mean():.3f}")
    
    with col2:
        st.metric("Avg Confidence", f"{df_bundles['Category_Confidence'].mean():.3f}")
    
    with col3:
        st.metric("Avg Lift", f"{df_bundles['Category_Lift'].mean():.2f}")
    
    with col4:
        if 'Total_Margin' in df_bundles.columns:
            st.metric("Avg Margin", f"Rp {df_bundles['Total_Margin'].mean():,.0f}")


def plot_score_distribution(df_bundles):
    """
    Plot distribusi TOPSIS score
    
    Args:
        df_bundles: DataFrame bundling dengan Topsis_Score
    """
    if df_bundles is None or df_bundles.empty or 'Topsis_Score' not in df_bundles.columns:
        return
    
    st.markdown("### 📊 Distribusi TOPSIS Score")
    
    fig, ax = plt.subplots(figsize=FIGURE_SIZE_MEDIUM)
    
    ax.hist(df_bundles['Topsis_Score'], bins=30, color=CHART_COLORS['primary'], alpha=0.7, edgecolor='black')
    ax.axvline(df_bundles['Topsis_Score'].mean(), color='red', linestyle='--', 
               label=f"Mean: {df_bundles['Topsis_Score'].mean():.3f}")
    
    ax.set_xlabel('TOPSIS Score', fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    ax.set_title('Distribusi TOPSIS Score', fontsize=14, fontweight='bold')
    ax.legend()
    
    plt.tight_layout()
    st.pyplot(fig)
