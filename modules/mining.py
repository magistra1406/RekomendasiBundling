"""
Mining Module
Menangani FP-Growth, category analysis, dan product classification
"""

import pandas as pd
import numpy as np
import streamlit as st
from mlxtend.frequent_patterns import fpgrowth
from config import MIN_ITEM_COUNT


def build_basket_bool(df):
    """
    Bangun basket matrix untuk FP-Growth (optimized untuk memory)
    
    Args:
        df: DataFrame transaksi
    
    Returns:
        basket: DataFrame pivot counts
        basket_bool: Sparse boolean matrix
    """
    try:
        # Filter produk dengan count >= threshold
        item_counts = df['NAMA PRODUK'].value_counts()
        popular_items = item_counts[item_counts >= MIN_ITEM_COUNT].index
        df_filtered = df[df['NAMA PRODUK'].isin(popular_items)].copy()
        
        st.write(f"📉 Optimasi Memori: Mengurangi produk dari {len(item_counts)} menjadi {len(popular_items)}")
        
        if df_filtered.empty:
            return None, None
        
        # Pivot table
        basket = df_filtered.groupby(['FAKTUR', 'NAMA PRODUK']).size().unstack(fill_value=0)
        basket_bool = (basket > 0).astype(pd.SparseDtype("bool", False))
        
        return basket, basket_bool
        
    except Exception as e:
        st.error(f"❌ Gagal membuat basket matrix: {e}")
        return None, None


def compute_product_stats(df):
    """
    Hitung statistik produk: qty, harga, margin, kategori
    
    Args:
        df: DataFrame transaksi
    
    Returns:
        DataFrame statistik per produk
    """
    try:
        grp = df.groupby('NAMA PRODUK').agg(
            invoice_count=('FAKTUR', 'nunique'),
            total_qty=('QTY', 'sum'),
            avg_price=('HARGA JUAL', 'mean'),
            avg_cost=('HARGA POKOK', 'mean'),
            kategori=('KATEGORI', 'first')
        )
        
        grp['avg_margin'] = (grp['avg_price'] - grp['avg_cost']).fillna(0.0)
        
        # Clean kategori
        grp['kategori'] = grp['kategori'].astype(str).str.strip().str.upper()
        grp['kategori'] = grp['kategori'].replace({'NONE': None, 'NAN': None, '': None})
        
        # Display info
        st.write(f"📊 **Statistik Produk:**")
        st.write(f"- Total produk unik: **{len(grp)}**")
        st.write(f"- Produk dengan kategori: **{grp['kategori'].notna().sum()}**")
        st.write(f"- Avg margin per produk: **Rp {grp['avg_margin'].mean():,.0f}**")
        
        return grp
        
    except Exception as e:
        st.error(f"❌ Gagal menghitung statistik produk: {e}")
        import traceback
        st.code(traceback.format_exc())
        return None


def analyze_category_pairs(df, min_support=0.01, min_confidence=0.3):
    """
    Analisis pasangan kategori yang sering muncul bersamaan menggunakan FP-Growth
    
    Args:
        df: DataFrame transaksi
        min_support: Minimum support untuk FP-Growth
        min_confidence: Minimum confidence untuk filter asosiasi
    
    Returns:
        df_cat_pairs: DataFrame pasangan kategori
        n_trans: Jumlah transaksi
    """
    st.write("### 🏷️ Tahap 1: Analisis Pasangan Kategori")
    
    try:
        # Filter data dengan kategori valid
        df_clean = df[df['KATEGORI'].notna() & (df['KATEGORI'] != 'NONE')].copy()
        
        if df_clean.empty:
            st.error("❌ Tidak ada data dengan kategori yang valid")
            return None, 0
        
        # Buat category basket
        category_basket = df_clean.groupby(['FAKTUR', 'KATEGORI']).size().unstack(fill_value=0)
        category_basket_bool = (category_basket > 0).astype(pd.SparseDtype("bool", False))
        
        n_trans = len(category_basket_bool)
        
        st.write(f"📊 Total transaksi dengan kategori: **{n_trans}**")
        st.write(f"📦 Jumlah kategori unik: **{len(category_basket_bool.columns)}**")
        
        # FP-Growth
        with st.spinner("🔍 Mencari pasangan kategori populer..."):
            frequent_cats = fpgrowth(category_basket_bool, min_support=min_support, use_colnames=True)
            
            if frequent_cats.empty:
                st.warning("❌ Tidak ada pasangan kategori yang memenuhi minimum support")
                return None, n_trans
            
            # Filter hanya pairs (length = 2)
            frequent_cats['len'] = frequent_cats['itemsets'].apply(len)
            cat_pairs = frequent_cats[frequent_cats['len'] == 2].copy()
            
            if cat_pairs.empty:
                st.warning("❌ Tidak ada pasangan kategori yang ditemukan")
                return None, n_trans
            
            # Hitung metrics
            results = []
            filtered_count = 0
            
            for _, row in cat_pairs.iterrows():
                cats = list(row['itemsets'])
                cat_a, cat_b = sorted(cats)
                
                count_a = category_basket_bool[cat_a].sum()
                count_b = category_basket_bool[cat_b].sum()
                count_both = (category_basket_bool[cat_a] & category_basket_bool[cat_b]).sum()
                
                support = count_both / n_trans
                conf_ab = count_both / count_a if count_a > 0 else 0
                conf_ba = count_both / count_b if count_b > 0 else 0
                confidence = max(conf_ab, conf_ba)
                lift = support / ((count_a/n_trans) * (count_b/n_trans)) if count_a > 0 and count_b > 0 else 0
                
                # Filter berdasarkan confidence
                if confidence >= min_confidence:
                    results.append({
                        'Kategori_A': cat_a,
                        'Kategori_B': cat_b,
                        'support': support,
                        'confidence': confidence,
                        'conf_ab': conf_ab,
                        'conf_ba': conf_ba,
                        'lift': lift,
                        'count_both': int(count_both),
                        'count_a': int(count_a),
                        'count_b': int(count_b)
                    })
                else:
                    filtered_count += 1
            
            df_cat_pairs = pd.DataFrame(results).sort_values('support', ascending=False)
            
            if df_cat_pairs.empty:
                st.error(f"❌ Tidak ada pasangan kategori dengan confidence >= {min_confidence:.1%}")
                st.info("💡 Coba turunkan min_confidence atau min_support")
                return None, n_trans
            
            st.success(f"✅ Ditemukan **{len(df_cat_pairs)}** pasangan kategori dengan confidence >= {min_confidence:.1%}")
            
            if filtered_count > 0:
                st.info(f"🔍 Filtered out {filtered_count} pasangan dengan confidence rendah")
            
            # Display preview
            display_cols = ['Kategori_A', 'Kategori_B', 'support', 'confidence', 'conf_ab', 'conf_ba', 'lift', 'count_both']
            st.dataframe(df_cat_pairs[display_cols].head(10), use_container_width=True)
            
            return df_cat_pairs, n_trans
            
    except Exception as e:
        st.error(f"❌ Error analisis kategori: {e}")
        import traceback
        st.code(traceback.format_exc())
        return None, 0


def classify_products_in_categories(df, stats, percentile_fast=75, percentile_slow=25):
    """
    Klasifikasi produk sebagai Fast/Slow Moving dalam setiap kategori
    
    Args:
        df: DataFrame transaksi
        stats: DataFrame statistik produk
        percentile_fast: Persentil untuk Fast Moving
        percentile_slow: Persentil untuk Slow Moving
    
    Returns:
        dict klasifikasi per kategori
    """
    st.write("### 📊 Tahap 2: Klasifikasi Produk per Kategori")
    
    if stats is None or df is None:
        return None
    
    classification = {}
    df_clean = df[df['KATEGORI'].notna() & (df['KATEGORI'] != 'NONE')].copy()
    categories = df_clean['KATEGORI'].unique()
    
    for cat in categories:
        products_in_cat = df_clean[df_clean['KATEGORI'] == cat]['NAMA PRODUK'].unique()
        cat_stats = stats[stats.index.isin(products_in_cat)].copy()
        
        if len(cat_stats) < 2:
            continue
        
        qty_values = cat_stats['total_qty']
        threshold_fast = qty_values.quantile(percentile_fast / 100)
        threshold_slow = qty_values.quantile(percentile_slow / 100)
        
        fast_products = cat_stats[cat_stats['total_qty'] >= threshold_fast].index.tolist()
        slow_products = cat_stats[cat_stats['total_qty'] <= threshold_slow].index.tolist()
        
        classification[cat] = {
            'fast': fast_products,
            'slow': slow_products,
            'threshold_fast': threshold_fast,
            'threshold_slow': threshold_slow,
            'total_products': len(cat_stats)
        }
    
    # Display summary
    summary_data = []
    for cat, info in classification.items():
        summary_data.append({
            'Kategori': cat,
            'Total Produk': info['total_products'],
            'Fast Moving': len(info['fast']),
            'Slow Moving': len(info['slow']),
            'Threshold Fast': f"{info['threshold_fast']:.0f}",
            'Threshold Slow': f"{info['threshold_slow']:.0f}"
        })
    
    df_summary = pd.DataFrame(summary_data).sort_values('Total Produk', ascending=False)
    st.dataframe(df_summary, use_container_width=True)
    
    return classification
