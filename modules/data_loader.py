"""
Data Loader Module
Menangani loading, validasi, dan preprocessing data
"""

import pandas as pd
import streamlit as st
from config import COLUMN_MAPPING, REQUIRED_COLUMNS, SUPPORTED_FORMATS


@st.cache_data
def load_dataset(file):
    """
    Load dataset dengan auto-detect format
    
    Mendukung:
    - Format Baru: No Faktur, Nama Produk, Harga Modal, Harga Jual, Qty, Kategori Baru
    - Format Lama: FAKTUR, NAMA PRODUK, HARGA POKOK, HARGA JUAL, QTY, KATEGORI
    
    Args:
        file: uploaded file object dari st.file_uploader
    
    Returns:
        DataFrame yang sudah dibersihkan atau None jika gagal
    """
    df = None
    file_ext = file.name.split('.')[-1].lower()
    
    # Validasi ekstensi
    if file_ext not in SUPPORTED_FORMATS:
        st.error(f"❌ Format tidak didukung: {file_ext}")
        return None
    
    try:
        # Baca file berdasarkan ekstensi
        if file_ext in ['xlsx', 'xls']:
            df = pd.read_excel(file, engine='calamine')
        else:
            # CSV with multiple encoding attempts
            try:
                df = pd.read_csv(file, encoding="utf-8", sep=None, engine="python")
            except:
                try:
                    df = pd.read_csv(file, encoding="latin1", sep=None, engine="python")
                except:
                    file.seek(0)
                    df = pd.read_csv(file, encoding="latin1", sep=";")
        
        if df is None or df.empty:
            st.error("❌ File kosong atau tidak valid")
            return None
        
        # Deteksi dan normalisasi format
        df = detect_and_normalize_format(df)
        
        if df is None:
            return None
        
        # Data cleaning
        df = clean_dataframe(df)
        
        if df is None or df.empty:
            st.error("❌ Data kosong setelah cleaning")
            return None
        
        # Display info
        display_data_info(df)
        
        return df
        
    except Exception as e:
        st.error(f"❌ Gagal membaca file: {e}")
        import traceback
        st.code(traceback.format_exc())
        return None


def detect_and_normalize_format(df):
    """
    Deteksi format data dan normalisasi ke format standar
    
    Args:
        df: DataFrame original
    
    Returns:
        DataFrame dengan kolom standar atau None jika gagal
    """
    st.write("### 📋 Deteksi Format Data")
    
    # Cek format baru
    if "No Faktur" in df.columns or "Nama Produk" in df.columns:
        st.info("✅ Format Baru terdeteksi (No Faktur, Nama Produk, dll)")
        
        # Rename ke format standar
        for old_col, new_col in COLUMN_MAPPING.items():
            if old_col in df.columns:
                df.rename(columns={old_col: new_col}, inplace=True)
    
    else:
        st.info("✅ Format Lama terdeteksi (FAKTUR, NAMA PRODUK, dll)")
        # Uppercase untuk konsistensi
        df.columns = df.columns.str.upper().str.strip()
    
    # Validasi kolom wajib
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    
    if missing_cols:
        st.error(f"❌ Kolom wajib tidak ditemukan: {missing_cols}")
        st.write("📊 Kolom yang ada:", list(df.columns))
        return None
    
    st.success(f"✅ Data berhasil dimuat: {len(df)} baris, {len(df.columns)} kolom")
    
    return df


def clean_dataframe(df):
    """
    Bersihkan dan validasi data
    
    Args:
        df: DataFrame input
    
    Returns:
        DataFrame yang sudah dibersihkan
    """
    st.write("### 🧹 Membersihkan Data...")
    
    initial_rows = len(df)
    
    # Clean QTY
    if "QTY" in df.columns:
        df["QTY"] = pd.to_numeric(df["QTY"], errors="coerce").fillna(0).astype(int)
        df = df[df["QTY"] > 0]  # Hapus qty <= 0
    
    # Clean Harga
    for col in ["HARGA JUAL", "HARGA POKOK"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    
    # Clean Nama Produk
    if "NAMA PRODUK" in df.columns:
        df["NAMA PRODUK"] = df["NAMA PRODUK"].astype(str).str.strip().str.upper()
        df = df[df["NAMA PRODUK"].str.len() > 0]
        df = df[~df["NAMA PRODUK"].isin(['NAN', 'NONE', 'NULL', ''])]
    else:
        st.error("❌ Kolom 'NAMA PRODUK' tidak ditemukan")
        return None
    
    # Clean Kategori
    if "KATEGORI" in df.columns:
        df["KATEGORI"] = df["KATEGORI"].astype(str).str.strip().str.upper()
        df["KATEGORI"] = df["KATEGORI"].replace({'NAN': None, 'NONE': None, '': None, 'NULL': None})
        df = df[df["KATEGORI"].notna()]
    else:
        st.error("❌ Kolom 'KATEGORI' tidak ditemukan")
        return None
    
    # Clean Faktur
    if "FAKTUR" in df.columns:
        df["FAKTUR"] = df["FAKTUR"].astype(str).str.strip()
        df = df[df["FAKTUR"].str.len() > 0]
    
    final_rows = len(df)
    removed_rows = initial_rows - final_rows
    
    st.write(f"✅ Setelah cleaning: {final_rows:,} baris valid ({removed_rows:,} baris dihapus)")
    
    return df


def display_data_info(df):
    """
    Tampilkan informasi summary data
    
    Args:
        df: DataFrame
    """
    st.write(f"📦 **Kategori unik:** {df['KATEGORI'].nunique()}")
    st.write(f"🏷️ **Produk unik:** {df['NAMA PRODUK'].nunique()}")
    st.write(f"📊 **Total transaksi:** {df['FAKTUR'].nunique():,}")
    
    # Preview data
    with st.expander("👀 Preview Data (5 baris pertama)"):
        st.dataframe(df.head(), use_container_width=True)


def get_data_summary(df):
    """
    Dapatkan summary statistik data untuk sidebar
    
    Args:
        df: DataFrame
    
    Returns:
        dict dengan statistik
    """
    if df is None or df.empty:
        return None
    
    return {
        'total_transaksi': df['FAKTUR'].nunique(),
        'total_produk': df['NAMA PRODUK'].nunique(),
        'total_kategori': df['KATEGORI'].nunique(),
        'total_rows': len(df)
    }
