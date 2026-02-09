"""
Sidebar Component
Menangani semua UI di sidebar
"""

import streamlit as st
from modules.data_loader import load_dataset, get_data_summary


def render_sidebar(uploaded_file=None):
    """
    Render sidebar dengan konfigurasi dan info
    
    Args:
        uploaded_file: File yang di-upload (opsional)
    
    Returns:
        uploaded_file object
    """
    with st.sidebar:
        st.header("⚙️ Konfigurasi Sistem")
        
        # Format data info
        _display_format_info()
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Upload Data Transaksi (CSV/Excel)",
            type=['csv', 'xlsx', 'xls'],
            help="Pastikan file memiliki kolom wajib yang tercantum di atas"
        )
        
        # Display data summary jika file sudah diupload
        if uploaded_file:
            _display_data_summary(uploaded_file)
        
        st.markdown("---")
        
        # Additional info
        _display_help_info()
        
        return uploaded_file


def _display_format_info():
    """Tampilkan info format data yang didukung"""
    with st.expander("📋 Format Data yang Didukung"):
        st.write("**Format Baru (Recommended):**")
        st.code("""
No Faktur | Nama Produk | Harga Modal | Harga Jual | Qty | Kategori Baru
JL0001    | AQUA 600ML  | 2500        | 3000       | 2   | MINUMAN
        """, language="text")
        
        st.write("**Format Lama (Tetap Didukung):**")
        st.code("""
FAKTUR | NAMA PRODUK | HARGA POKOK | HARGA JUAL | QTY | KATEGORI
INV001 | AQUA 600ML  | 2500        | 3000       | 2   | MINUMAN
        """, language="text")
        
        st.info("💡 Sistem akan auto-detect format Anda")
        
        st.markdown("---")
        st.write("**Kolom Wajib:**")
        st.write("✅ Faktur/No Faktur")
        st.write("✅ Nama Produk")
        st.write("✅ Qty")
        st.write("✅ Kategori/Kategori Baru")
        st.write("✅ Harga Modal/Harga Pokok")
        st.write("✅ Harga Jual")


def _display_data_summary(uploaded_file):
    """Tampilkan summary data yang sudah diupload"""
    try:
        # Load temporary untuk mendapatkan summary
        temp_df = load_dataset(uploaded_file)
        
        if temp_df is not None:
            summary = get_data_summary(temp_df)
            
            if summary:
                st.success("✅ Data Valid!")
                st.metric("📊 Total Transaksi", f"{summary['total_transaksi']:,}")
                st.metric("🏷️ Total Produk Unik", f"{summary['total_produk']:,}")
                st.metric("📦 Total Kategori", f"{summary['total_kategori']}")
        else:
            st.error("❌ Gagal membaca file.")
        
        # Reset file pointer untuk digunakan lagi
        uploaded_file.seek(0)
        
    except Exception as e:
        st.error(f"Error: {e}")


def _display_help_info():
    """Tampilkan informasi bantuan"""
    with st.expander("❓ Bantuan"):
        st.write("""
        **Cara Menggunakan:**
        
        1. **Upload Data**
           - Upload file transaksi (.csv atau .xlsx)
           - Pastikan memiliki kolom wajib
        
        2. **TAHAP 1: Generate Bundling**
           - Atur parameter FP-Growth
           - Klik "Generate Bundling"
           - Tunggu proses mining selesai
        
        3. **TAHAP 2: Ranking dengan TOPSIS**
           - Tentukan bobot kriteria (AHP)
           - Atur diversifikasi
           - Klik "Jalankan Ranking"
        
        4. **Download Hasil**
           - Download CSV hasil ranking
           - Gunakan untuk implementasi
        
        **Kontak:**
        Jika ada masalah, hubungi tim development.
        """)


def render_fpgrowth_config():
    """
    Render konfigurasi FP-Growth
    
    Returns:
        dict dengan parameter FP-Growth
    """
    st.write("### ⚙️ Pengaturan FP-Growth")
    
    col1, col2 = st.columns(2)
    
    with col1:
        min_support_cat = st.number_input(
            "Min Support Kategori",
            0.001, 0.1, 0.01, 0.001,
            format="%.3f",
            help="Minimum kemunculan pasangan kategori"
        )
        st.caption("🔍 Recommended: 0.005 - 0.02")
        
        min_confidence = st.number_input(
            "Min Confidence (Asosiasi)",
            0.1, 0.9, 0.3, 0.05,
            format="%.2f",
            help="Minimum confidence untuk filter pasangan kategori"
        )
        st.caption("📊 Recommended: 0.2 - 0.5")
    
    with col2:
        percentile_fast = st.slider(
            "Percentile Fast Moving (%)",
            50, 95, 75,
            help="Produk di atas persentil ini = Fast Moving"
        )
        
        percentile_slow = st.slider(
            "Percentile Slow Moving (%)",
            5, 50, 25,
            help="Produk di bawah persentil ini = Slow Moving"
        )
    
    # Info box
    _display_parameter_info(min_support_cat, min_confidence)
    
    return {
        'min_support_cat': min_support_cat,
        'min_confidence': min_confidence,
        'percentile_fast': percentile_fast,
        'percentile_slow': percentile_slow
    }


def _display_parameter_info(min_support, min_confidence):
    """Tampilkan penjelasan parameter"""
    st.markdown("---")
    st.write("**📌 Penjelasan Parameter:**")
    
    col_info1, col_info2 = st.columns(2)
    
    with col_info1:
        st.info(f"""
        **Support = {min_support:.1%}**
        
        Artinya: Pasangan kategori harus muncul di minimal **{min_support:.1%}** dari total transaksi
        
        Contoh: Dari 10,000 transaksi, pasangan MINUMAN × MAKANAN harus muncul minimal **{int(10000 * min_support)}x**
        """)
    
    with col_info2:
        st.info(f"""
        **Confidence = {min_confidence:.1%}**
        
        Artinya: Jika customer beli kategori A, minimal ada **{min_confidence:.1%}** kemungkinan dia juga beli kategori B
        
        Contoh: Dari customer yang beli MINUMAN, minimal **{min_confidence:.1%}** juga beli MAKANAN
        """)


def render_topsis_config():
    """
    Render konfigurasi TOPSIS dan AHP
    
    Returns:
        dict dengan parameter TOPSIS
    """
    st.write("### ⚙️ Pengaturan TOPSIS & Diversifikasi")
    
    max_per_category = st.slider(
        "Max Bundling per Kategori Pair",
        1, 10, 3,
        help="Batasi jumlah bundling per pasangan kategori"
    )
    
    st.info(f"💡 Setiap pasangan kategori maksimal **{max_per_category}** bundling di hasil Top N")
    
    return {
        'max_per_category': max_per_category
    }
