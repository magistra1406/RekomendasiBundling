"""
Main Entry Point
Aplikasi Streamlit untuk Product Bundling System
(Versi aman untuk Streamlit Community Cloud)
"""

import streamlit as st
from config import APP_TITLE, APP_SUBTITLE, PAGE_ICON


# ==================== PAGE CONFIG ====================
st.set_page_config(
    layout="wide",
    page_title=APP_TITLE,
    page_icon=PAGE_ICON
)


# ==================== SESSION STATE ====================
from modules.session import initialize_session_state
initialize_session_state()


# ==================== SIDEBAR ====================
from components.sidebar import render_sidebar
uploaded_file = render_sidebar()


# ==================== MAIN CONTENT ====================
st.title(f"{PAGE_ICON} {APP_TITLE}")
st.write(f"**{APP_SUBTITLE}**")
st.markdown("---")


# ==================== TAHAP 1: FP-GROWTH ====================
st.header("📦 TAHAP 1: Generate Bundling dengan FP-Growth")
st.write("**Langkah:** Analisis Pasangan Kategori → Klasifikasi Fast/Slow → Generate Bundling")
st.info("💡 Tahap ini akan generate bundling yang memenuhi minimum support & confidence")

with st.expander("⚙️ Pengaturan FP-Growth", expanded=True):
    from components.fpgrowth_config import render_fpgrowth_config
    fpgrowth_params = render_fpgrowth_config()

st.markdown("---")

if uploaded_file:
    st.success("✅ File sudah diunggah - Siap generate bundling!")
else:
    st.warning("❌ Belum ada file - Upload file terlebih dahulu")

can_run_fpgrowth = uploaded_file is not None


# ==================== BUTTON FP-GROWTH ====================
if st.button("🚀 GENERATE BUNDLING (FP-Growth)", type="primary", disabled=not can_run_fpgrowth):

    # 🔥 LAZY IMPORT (KRUSIAL UNTUK STREAMLIT CLOUD)
    from modules.data_loader import load_dataset
    from modules.bundling import (
        analyze_category_pairs,
        compute_product_stats,
        classify_products_in_categories,
        generate_category_based_bundles
    )

    uploaded_file.seek(0)
    df = load_dataset(uploaded_file)

    if df is None:
        st.error("❌ Gagal membaca dataset")
        st.stop()

    st.session_state.df = df

    with st.spinner("⏳ Memproses FP-Growth untuk generate bundling..."):
        cat_pairs, _ = analyze_category_pairs(
            df,
            min_support=fpgrowth_params["min_support_cat"],
            min_confidence=fpgrowth_params["min_confidence"]
        )

        if cat_pairs is None or cat_pairs.empty:
            st.error("❌ Tidak ditemukan pasangan kategori")
            st.stop()

        stats = compute_product_stats(df)
        classification = classify_products_in_categories(
            df,
            stats,
            fpgrowth_params["percentile_fast"],
            fpgrowth_params["percentile_slow"]
        )

        df_bundles = generate_category_based_bundles(
            df,
            cat_pairs,
            classification,
            stats
        )

        if df_bundles is None or df_bundles.empty:
            st.error("❌ Tidak ada bundling yang dihasilkan")
            st.stop()

        st.session_state.df_bundles_catfirst = df_bundles
        st.session_state.cat_pairs = cat_pairs
        st.session_state.product_stats = stats
        st.session_state.fpgrowth_done = True
        st.session_state.topsis_done = False

    st.success("✅ Bundling berhasil di-generate!")
    st.balloons()
    st.rerun()


# ==================== HASIL FP-GROWTH ====================
if st.session_state.fpgrowth_done:
    st.markdown("---")
    st.subheader("📊 Hasil Bundling dari FP-Growth")

    df_bundles = st.session_state.df_bundles_catfirst
    cat_pairs = st.session_state.cat_pairs

    col1, col2, col3 = st.columns(3)
    col1.metric("🔥 Total Bundling", f"{len(df_bundles):,}")
    col2.metric("📦 Pasangan Kategori", len(cat_pairs))
    col3.metric(
        "🏷️ Produk Terlibat",
        len(set(df_bundles["Produk_A"]) | set(df_bundles["Produk_B"]))
    )

    from config import DISPLAY_COLS_RAW
    st.dataframe(
        df_bundles[DISPLAY_COLS_RAW].head(20),
        use_container_width=True
    )

    from components.summary import display_summary_metrics
    display_summary_metrics(df_bundles)

    from components.visualizations import (
        plot_strategy_distribution,
        display_category_pair_table
    )

    colv1, colv2 = st.columns(2)
    with colv1:
        plot_strategy_distribution(df_bundles)
    with colv2:
        display_category_pair_table(df_bundles, cat_pairs, top_n=10)

    from modules.utils import create_download_button
    create_download_button(
        df_bundles,
        "bundling_fpgrowth_all.csv",
        "⬇️ Download Semua Bundling (Belum Ranking)"
    )


# ==================== TAHAP 2: TOPSIS ====================
if st.session_state.fpgrowth_done:
    st.markdown("---")
    st.header("🏆 TAHAP 2: Ranking Bundling (AHP + TOPSIS)")

    from config import BUNDLING_CRITERIA
    from components.topsis_config import render_topsis_config
    topsis_params = render_topsis_config()

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔄 Gunakan Bobot Default"):
            from modules.ahp import get_default_weights
            st.session_state.ahp_weights_bundling = get_default_weights()
            st.rerun()

    with col2:
        if st.button("✏️ Input Manual Pairwise AHP"):
            st.session_state.show_manual_bundling = not st.session_state.show_manual_bundling
            st.rerun()

    if st.session_state.show_manual_bundling:
        from modules.ahp import (
            create_pairwise_matrix_ui,
            calculate_ahp_weights,
            display_ahp_weights
        )

        matrix = create_pairwise_matrix_ui(BUNDLING_CRITERIA, "Bundling")

        if st.button("✅ Hitung Bobot AHP", type="primary"):
            weights, cr, _ = calculate_ahp_weights(matrix)
            st.session_state.ahp_weights_bundling = weights
            st.session_state.cr_bundling = cr
            st.rerun()

    if st.session_state.ahp_weights_bundling is not None:
        from modules.ahp import display_ahp_weights
        display_ahp_weights(
            st.session_state.ahp_weights_bundling,
            BUNDLING_CRITERIA,
            st.session_state.get("cr_bundling")
        )

    can_run_topsis = st.session_state.ahp_weights_bundling is not None

    if st.button("🏆 JALANKAN RANKING (TOPSIS)", type="primary", disabled=not can_run_topsis):

        from modules.topsis import apply_topsis_ranking, diversify_top_results

        with st.spinner("⏳ Menjalankan TOPSIS..."):
            ranked = apply_topsis_ranking(
                st.session_state.df_bundles_catfirst,
                st.session_state.ahp_weights_bundling
            )

            final = diversify_top_results(
                ranked,
                topsis_params["max_per_category"],
                st.session_state.product_stats
            )

            st.session_state.df_bundles_ranked = final
            st.session_state.topsis_done = True

        st.success("✅ Ranking TOPSIS selesai!")
        st.rerun()


# ==================== HASIL TOPSIS ====================
if st.session_state.topsis_done:
    st.markdown("---")
    st.subheader("🏆 Top Rekomendasi Bundling")

    from config import DISPLAY_COLS_RANKED
    df_final = st.session_state.df_bundles_ranked

    st.dataframe(
        df_final[DISPLAY_COLS_RANKED].head(20),
        use_container_width=True
    )

    from modules.topsis import display_topsis_summary
    display_topsis_summary(df_final)

    from components.visualizations import plot_top_bundles_bar
    plot_top_bundles_bar(df_final, top_n=10)

    from modules.utils import create_download_button
    create_download_button(
        df_final,
        "bundling_final_ranked.csv",
        "⬇️ Download Hasil Final"
    )

    st.balloons()
    st.success("🎉 Analisis selesai!")
