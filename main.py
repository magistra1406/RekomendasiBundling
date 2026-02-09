"""
Main Entry Point
Aplikasi Streamlit untuk Product Bundling System
"""

import streamlit as st
from config import APP_TITLE, APP_SUBTITLE, PAGE_ICON
from modules import (
    initialize_session_state,
    load_dataset,
    compute_product_stats,
    analyze_category_pairs,
    classify_products_in_categories,
    generate_category_based_bundles,
    apply_topsis_ranking,
    diversify_top_results,
    calculate_ahp_weights,
    create_pairwise_matrix_ui,
    display_ahp_weights,
    get_default_weights,
    create_download_button
)
from components import (
    render_sidebar,
    render_fpgrowth_config,
    render_topsis_config,
    plot_top_bundles_bar,
    plot_strategy_distribution,
    display_category_pair_table,
    display_summary_metrics
)


# ==================== PAGE CONFIG ====================
st.set_page_config(
    layout="wide",
    page_title=APP_TITLE,
    page_icon=PAGE_ICON
)

# Initialize session state
initialize_session_state()


# ==================== SIDEBAR ====================
uploaded_file = render_sidebar()


# ==================== MAIN CONTENT ====================
st.title(f"{PAGE_ICON} {APP_TITLE}")
st.write(f"**{APP_SUBTITLE}**")

st.markdown("---")


# ==================== TAHAP 1: FP-GROWTH BUNDLING ====================
st.header("📦 TAHAP 1: Generate Bundling dengan FP-Growth")
st.write("**Langkah:** Analisis Pasangan Kategori → Klasifikasi Fast/Slow → Generate Bundling")
st.info("💡 Tahap ini akan generate bundling yang memenuhi minimum support & confidence")

with st.expander("⚙️ Pengaturan FP-Growth", expanded=True):
    fpgrowth_params = render_fpgrowth_config()

# Status Check Tahap 1
st.markdown("---")

if uploaded_file:
    st.success("✅ File sudah diunggah - Siap generate bundling!")
else:
    st.warning("❌ Belum ada file - Upload file terlebih dahulu")

can_run_fpgrowth = (uploaded_file is not None)

# Tombol Generate Bundling
if st.button("🚀 GENERATE BUNDLING (FP-Growth)", type="primary", disabled=not can_run_fpgrowth):
    uploaded_file.seek(0)
    df = load_dataset(uploaded_file)
    
    if df is not None:
        st.session_state.df = df
        
        with st.spinner("⏳ Memproses FP-Growth untuk generate bundling..."):
            # Step 1: Analisis Pasangan Kategori
            cat_pairs, n_trans = analyze_category_pairs(
                df,
                min_support=fpgrowth_params['min_support_cat'],
                min_confidence=fpgrowth_params['min_confidence']
            )
            
            if cat_pairs is None or cat_pairs.empty:
                st.error("❌ Tidak dapat melanjutkan: Tidak ada pasangan kategori yang ditemukan")
                st.stop()
            
            st.markdown("---")
            
            # Step 2: Hitung Statistik Produk
            st.write("### 📈 Menghitung Statistik Produk...")
            stats = compute_product_stats(df)
            
            if stats is None:
                st.error("❌ Gagal menghitung statistik produk")
                st.stop()
            
            # Step 3: Klasifikasi Produk
            classification = classify_products_in_categories(
                df,
                stats,
                fpgrowth_params['percentile_fast'],
                fpgrowth_params['percentile_slow']
            )
            
            if classification is None:
                st.error("❌ Gagal mengklasifikasi produk")
                st.stop()
            
            st.markdown("---")
            
            # Step 4: Generate Bundling
            df_bundles = generate_category_based_bundles(
                df,
                cat_pairs,
                classification,
                stats,
                top_n_pairs=None  # Generate semua
            )
            
            if df_bundles is None or df_bundles.empty:
                st.error("❌ Tidak ada bundling yang dihasilkan")
                st.stop()
            
            # Simpan ke session state
            st.session_state.df_bundles_catfirst = df_bundles
            st.session_state.cat_pairs = cat_pairs
            st.session_state.classification = classification
            st.session_state.product_stats = stats
            st.session_state.fpgrowth_done = True
            st.session_state.topsis_done = False  # Reset TOPSIS
            
            st.success("✅ Bundling berhasil di-generate!")
            st.balloons()
            st.rerun()


# ==================== TAMPILKAN HASIL FP-GROWTH ====================
if st.session_state.fpgrowth_done and st.session_state.df_bundles_catfirst is not None:
    st.markdown("---")
    st.success("✅ **Bundling sudah di-generate!**")
    
    df_bundles_raw = st.session_state.df_bundles_catfirst
    cat_pairs = st.session_state.cat_pairs
    
    # Metrics
    st.subheader("📊 Hasil Bundling dari FP-Growth (Belum Di-Ranking)")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("🔥 Total Bundling", f"{len(df_bundles_raw):,}")
    col2.metric("📦 Pasangan Kategori", len(cat_pairs))
    col3.metric("🏷️ Produk Terlibat", len(set(df_bundles_raw['Produk_A'].tolist() + df_bundles_raw['Produk_B'].tolist())))
    
    st.info(f"💡 FP-Growth menemukan **{len(df_bundles_raw):,}** kombinasi bundling potensial!")
    
    # Preview
    with st.expander("👀 Preview Bundling (20 data pertama)", expanded=False):
        from config import DISPLAY_COLS_RAW
        display_cols = [c for c in DISPLAY_COLS_RAW if c in df_bundles_raw.columns]
        st.dataframe(df_bundles_raw[display_cols].head(20), use_container_width=True)
    
    # Summary Metrics
    display_summary_metrics(df_bundles_raw)
    
    # Visualisasi
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        plot_strategy_distribution(df_bundles_raw)
    
    with col_chart2:
        display_category_pair_table(df_bundles_raw, cat_pairs, top_n=10)
    
    # Download
    create_download_button(
        df_bundles_raw,
        "bundling_fpgrowth_all.csv",
        "⬇️ Download Semua Bundling (Belum Ranking)"
    )
    
    st.info("💡 **Selanjutnya:** Tentukan bobot AHP dan jalankan TOPSIS untuk ranking bundling!")


# ==================== TAHAP 2: RANKING DENGAN TOPSIS ====================
if st.session_state.fpgrowth_done:
    st.markdown("---")
    st.header("🏆 TAHAP 2: Ranking Bundling dengan AHP + TOPSIS")
    st.write("**Langkah:** Tentukan Bobot Kriteria (AHP) → Jalankan Ranking (TOPSIS)")
    
    # AHP Configuration
    st.subheader("🔢 Konfigurasi Bobot Kriteria (AHP)")
    from config import BUNDLING_CRITERIA
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Gunakan Bobot Default"):
            st.session_state.ahp_weights_bundling = get_default_weights()
            st.session_state.show_manual_bundling = False
            st.session_state.pop('cr_bundling', None)
            st.rerun()
    
    with col2:
        if st.button("✏️ Input Manual Pairwise AHP"):
            st.session_state.show_manual_bundling = not st.session_state.show_manual_bundling
            st.rerun()
    
    # Manual AHP Input
    if st.session_state.show_manual_bundling:
        st.info("📝 Masukkan perbandingan berpasangan (AHP)")
        pairwise_matrix = create_pairwise_matrix_ui(BUNDLING_CRITERIA, "Bundling_Criteria")
        
        if st.button("✅ Hitung Bobot AHP", type="primary"):
            try:
                weights, cr, lambda_max = calculate_ahp_weights(pairwise_matrix)
                st.session_state.ahp_weights_bundling = weights
                st.session_state.cr_bundling = cr
                st.session_state.lambda_bundling = lambda_max
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error AHP: {e}")
        
        if 'cr_bundling' in st.session_state and st.session_state.ahp_weights_bundling is not None:
            st.success(f"✅ Bobot dihitung! CR = {st.session_state.cr_bundling:.4f}")
    
    # Display current weights
    if st.session_state.ahp_weights_bundling is not None:
        st.markdown("---")
        st.write("**✅ Bobot Kriteria Saat Ini:**")
        display_ahp_weights(
            st.session_state.ahp_weights_bundling,
            BUNDLING_CRITERIA,
            st.session_state.get('cr_bundling')
        )
    else:
        st.warning("⚠️ Belum ada bobot. Klik 'Gunakan Bobot Default' atau 'Input Manual'")
    
    # Diversifikasi Config
    st.markdown("---")
    topsis_params = render_topsis_config()
    
    # Status Check
    st.markdown("---")
    
    if st.session_state.ahp_weights_bundling is not None:
        st.success("✅ Bobot AHP sudah ditentukan - Siap ranking dengan TOPSIS!")
    else:
        st.warning("❌ Belum ada bobot AHP")
    
    can_run_topsis = (st.session_state.ahp_weights_bundling is not None)
    
    # Tombol Jalankan TOPSIS
    if st.button("🏆 JALANKAN RANKING (TOPSIS)", type="primary", disabled=not can_run_topsis):
        with st.spinner("⏳ Menjalankan TOPSIS untuk ranking bundling..."):
            df_bundles_raw = st.session_state.df_bundles_catfirst
            stats = st.session_state.product_stats
            
            # Apply TOPSIS
            df_bundles_ranked = apply_topsis_ranking(
                df_bundles_raw,
                st.session_state.ahp_weights_bundling
            )
            
            if df_bundles_ranked is not None:
                # Diversifikasi
                df_bundles_final = diversify_top_results(
                    df_bundles_ranked,
                    topsis_params['max_per_category'],
                    stats
                )
                
                if df_bundles_final is not None:
                    st.session_state.df_bundles_ranked = df_bundles_final
                    st.session_state.topsis_done = True
                    st.success("✅ Ranking TOPSIS selesai!")
                    st.rerun()


# ==================== TAMPILKAN HASIL TOPSIS ====================
if st.session_state.topsis_done and st.session_state.df_bundles_ranked is not None:
    st.markdown("---")
    st.success("✅ **Ranking TOPSIS Selesai!**")
    
    df_bundles_ranked = st.session_state.df_bundles_ranked
    
    st.subheader("🏆 Top Rekomendasi Bundling (Sudah Di-Ranking)")
    
    # Display table
    from config import DISPLAY_COLS_RANKED
    display_cols = [c for c in DISPLAY_COLS_RANKED if c in df_bundles_ranked.columns]
    st.dataframe(df_bundles_ranked[display_cols].head(20), use_container_width=True)
    
    # Summary metrics
    from modules.topsis import display_topsis_summary
    display_topsis_summary(df_bundles_ranked)
    
    # Visualisasi
    plot_top_bundles_bar(df_bundles_ranked, top_n=10)
    
    # Download
    create_download_button(
        df_bundles_ranked,
        "bundling_category_first_ahp_topsis_ranked.csv",
        "⬇️ Download Hasil Final (Ranked)"
    )
    
    st.balloons()
    st.success("🎉 **Analisis Selesai!** Hasil ranking sudah dapat didownload.")


# ==================== INFO JIKA BELUM MULAI ====================
if not st.session_state.fpgrowth_done:
    st.info("💡 **Mulai dari TAHAP 1:** Upload file dan generate bundling dengan FP-Growth terlebih dahulu.")
