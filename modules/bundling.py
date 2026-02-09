"""
Bundling Generation Module
Menangani pembuatan kandidat bundling dan diversifikasi
"""

import pandas as pd
import streamlit as st


def generate_category_based_bundles(df, cat_pairs, classification, stats, top_n_pairs=None):
    """
    Generate bundling Fast × Slow berdasarkan pasangan kategori populer
    
    Args:
        df: DataFrame transaksi
        cat_pairs: DataFrame pasangan kategori
        classification: Dict klasifikasi produk per kategori
        stats: DataFrame statistik produk
        top_n_pairs: Jumlah top pairs (None = semua)
    
    Returns:
        DataFrame bundling (belum di-rank)
    """
    st.write("### 🎯 Tahap 3: Generate Bundling Fast × Slow dari Kategori Populer")
    
    if cat_pairs is None or classification is None:
        st.warning("❌ Data kategori atau klasifikasi tidak lengkap")
        return None
    
    bundles = []
    validation_errors = []
    
    # Tentukan jumlah pairs yang diproses
    if top_n_pairs is None:
        top_cat_pairs = cat_pairs
        st.info(f"🔥 Generating bundling dari **SEMUA {len(cat_pairs)}** pasangan kategori!")
    else:
        top_cat_pairs = cat_pairs.head(top_n_pairs)
        st.info(f"📊 Generating bundling dari **Top {top_n_pairs}** pasangan kategori")
    
    progress_bar = st.progress(0)
    total_pairs = len(top_cat_pairs)
    
    for idx, (_, row) in enumerate(top_cat_pairs.iterrows()):
        cat_a = row['Kategori_A']
        cat_b = row['Kategori_B']
        
        if cat_a not in classification or cat_b not in classification:
            continue
        
        fast_a = classification[cat_a]['fast']
        slow_b = classification[cat_b]['slow']
        
        # Strategi 1: Fast (A) × Slow (B)
        for prod_a in fast_a[:5]:
            for prod_b in slow_b[:5]:
                if prod_a == prod_b:
                    continue
                
                # Validasi kategori
                actual_cat_a = stats.loc[prod_a, 'kategori'] if prod_a in stats.index else None
                actual_cat_b = stats.loc[prod_b, 'kategori'] if prod_b in stats.index else None
                
                if actual_cat_a != cat_a:
                    validation_errors.append(f"❌ {prod_a} bukan dari {cat_a}, tapi dari {actual_cat_a}")
                    continue
                
                if actual_cat_b != cat_b:
                    validation_errors.append(f"❌ {prod_b} bukan dari {cat_b}, tapi dari {actual_cat_b}")
                    continue
                
                margin_a = stats.loc[prod_a, 'avg_margin'] if prod_a in stats.index else 0
                margin_b = stats.loc[prod_b, 'avg_margin'] if prod_b in stats.index else 0
                
                bundles.append({
                    'Kategori_A': cat_a,
                    'Produk_A': prod_a,
                    'Speed_A': 'Fast',
                    'Kategori_B': cat_b,
                    'Produk_B': prod_b,
                    'Speed_B': 'Slow',
                    'Category_Support': row['support'],
                    'Category_Confidence': row['confidence'],
                    'Category_Lift': row['lift'],
                    'Total_Margin': margin_a + margin_b,
                    'Strategy': 'Fast(A) × Slow(B)'
                })
        
        # Strategi 2: Slow (A) × Fast (B)
        fast_b = classification[cat_b]['fast']
        slow_a = classification[cat_a]['slow']
        
        for prod_a in slow_a[:5]:
            for prod_b in fast_b[:5]:
                if prod_a == prod_b:
                    continue
                
                actual_cat_a = stats.loc[prod_a, 'kategori'] if prod_a in stats.index else None
                actual_cat_b = stats.loc[prod_b, 'kategori'] if prod_b in stats.index else None
                
                if actual_cat_a != cat_a:
                    validation_errors.append(f"❌ {prod_a} bukan dari {cat_a}, tapi dari {actual_cat_a}")
                    continue
                
                if actual_cat_b != cat_b:
                    validation_errors.append(f"❌ {prod_b} bukan dari {cat_b}, tapi dari {actual_cat_b}")
                    continue
                
                margin_a = stats.loc[prod_a, 'avg_margin'] if prod_a in stats.index else 0
                margin_b = stats.loc[prod_b, 'avg_margin'] if prod_b in stats.index else 0
                
                bundles.append({
                    'Kategori_A': cat_a,
                    'Produk_A': prod_a,
                    'Speed_A': 'Slow',
                    'Kategori_B': cat_b,
                    'Produk_B': prod_b,
                    'Speed_B': 'Fast',
                    'Category_Support': row['support'],
                    'Category_Confidence': row['confidence'],
                    'Category_Lift': row['lift'],
                    'Total_Margin': margin_a + margin_b,
                    'Strategy': 'Slow(A) × Fast(B)'
                })
        
        progress_bar.progress((idx + 1) / total_pairs)
    
    # Tampilkan error validasi
    if validation_errors:
        st.warning(f"⚠️ Ditemukan {len(validation_errors)} kesalahan kategori (sudah di-skip)")
        with st.expander("Lihat Detail Error Validasi"):
            for err in validation_errors[:20]:
                st.text(err)
    
    if not bundles:
        st.warning("❌ Tidak ada bundling yang dihasilkan")
        return None
    
    df_bundles = pd.DataFrame(bundles)
    
    # Validasi final
    validate_bundling_categories(df_bundles, stats)
    
    st.success(f"✅ Berhasil generate **{len(df_bundles)}** kandidat bundling (belum di-rank)")
    
    return df_bundles


def validate_bundling_categories(df_bundles, stats):
    """
    Validasi bahwa semua bundling memiliki kategori yang benar
    
    Args:
        df_bundles: DataFrame bundling
        stats: DataFrame statistik produk
    """
    st.write("### ✅ Validasi Akhir Bundling")
    
    invalid_count = 0
    
    for idx, row in df_bundles.iterrows():
        cat_a_claim = row['Kategori_A']
        cat_b_claim = row['Kategori_B']
        prod_a = row['Produk_A']
        prod_b = row['Produk_B']
        
        actual_cat_a = stats.loc[prod_a, 'kategori'] if prod_a in stats.index else None
        actual_cat_b = stats.loc[prod_b, 'kategori'] if prod_b in stats.index else None
        
        if actual_cat_a != cat_a_claim or actual_cat_b != cat_b_claim:
            invalid_count += 1
    
    if invalid_count == 0:
        st.success(f"✅ Semua {len(df_bundles)} bundling VALID! Tidak ada kategori yang salah.")
    else:
        st.error(f"❌ Ditemukan {invalid_count} bundling dengan kategori tidak sesuai!")


def diversify_top_results(df_bundles, max_per_category_pair=3, stats=None):
    """
    Diversifikasi hasil: Batasi jumlah bundling per pasangan kategori
    
    Args:
        df_bundles: DataFrame bundling
        max_per_category_pair: Max bundling per kategori pair
        stats: DataFrame statistik produk (untuk validasi)
    
    Returns:
        DataFrame bundling yang sudah di-diversifikasi
    """
    if df_bundles is None or df_bundles.empty:
        return df_bundles
    
    st.write(f"### 🎨 Diversifikasi Hasil (Max {max_per_category_pair} per pasangan kategori)")
    
    # Validasi kategori sebelum diversifikasi
    if stats is not None:
        _validate_categories_before_diversify(df_bundles, stats)
    
    # Buat identifier pasangan kategori
    df_bundles['Category_Pair'] = df_bundles.apply(
        lambda r: tuple(sorted([r['Kategori_A'], r['Kategori_B']])),
        axis=1
    )
    
    # Hitung distribusi sebelum
    before_counts = df_bundles['Category_Pair'].value_counts()
    st.write(f"📊 Sebelum diversifikasi: {len(before_counts)} pasangan kategori unik")
    
    # Filter: ambil max N per pasangan kategori
    diversified = []
    category_pair_count = {}
    
    for _, row in df_bundles.iterrows():
        cat_pair = row['Category_Pair']
        
        if cat_pair not in category_pair_count:
            category_pair_count[cat_pair] = 0
        
        if category_pair_count[cat_pair] < max_per_category_pair:
            diversified.append(row)
            category_pair_count[cat_pair] += 1
    
    df_diversified = pd.DataFrame(diversified)
    
    # Re-ranking
    if not df_diversified.empty:
        df_diversified['Rank'] = range(1, len(df_diversified) + 1)
        
        after_counts = df_diversified['Category_Pair'].value_counts()
        st.write(f"✅ Setelah diversifikasi: {len(after_counts)} pasangan kategori unik")
        st.write(f"📉 Bundling berkurang dari {len(df_bundles)} → {len(df_diversified)}")
        
        # Tampilkan statistik
        _display_diversification_stats(before_counts, after_counts)
    
    return df_diversified


def _validate_categories_before_diversify(df_bundles, stats):
    """Helper: Validasi kategori sebelum diversifikasi"""
    st.write("### 🔍 Validasi Kategori Produk")
    
    invalid_rows = []
    
    for idx, row in df_bundles.iterrows():
        prod_a = row['Produk_A']
        prod_b = row['Produk_B']
        cat_a_claim = row['Kategori_A']
        cat_b_claim = row['Kategori_B']
        
        actual_cat_a = stats.loc[prod_a, 'kategori'] if prod_a in stats.index else None
        actual_cat_b = stats.loc[prod_b, 'kategori'] if prod_b in stats.index else None
        
        if actual_cat_a != cat_a_claim:
            invalid_rows.append(f"Row {idx}: {prod_a} claim={cat_a_claim}, actual={actual_cat_a}")
        if actual_cat_b != cat_b_claim:
            invalid_rows.append(f"Row {idx}: {prod_b} claim={cat_b_claim}, actual={actual_cat_b}")
    
    if invalid_rows:
        st.error(f"❌ Ditemukan {len(invalid_rows)} inkonsistensi kategori!")
        with st.expander("Detail Inkonsistensi"):
            for err in invalid_rows[:10]:
                st.text(err)
    else:
        st.success("✅ Semua produk sudah sesuai kategorinya!")


def _display_diversification_stats(before_counts, after_counts):
    """Helper: Tampilkan statistik diversifikasi"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Top 5 Pasangan Kategori (Sebelum):**")
        before_top5 = before_counts.head(5).reset_index()
        before_top5.columns = ['Kategori Pair', 'Jumlah']
        before_top5['Kategori Pair'] = before_top5['Kategori Pair'].apply(
            lambda x: f"{x[0]} × {x[1]}"
        )
        st.dataframe(before_top5, use_container_width=True, hide_index=True)
    
    with col2:
        st.write("**Top 5 Pasangan Kategori (Sesudah):**")
        after_top5 = after_counts.head(5).reset_index()
        after_top5.columns = ['Kategori Pair', 'Jumlah']
        after_top5['Kategori Pair'] = after_top5['Kategori Pair'].apply(
            lambda x: f"{x[0]} × {x[1]}"
        )
        st.dataframe(after_top5, use_container_width=True, hide_index=True)
