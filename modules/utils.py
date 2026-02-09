"""
Utility Module
Helper functions untuk berbagai kebutuhan
"""

import streamlit as st
from config import SESSION_STATE_DEFAULTS


def initialize_session_state():
    """
    Inisialisasi semua session state variables dengan default values
    """
    for key, default_value in SESSION_STATE_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = default_value


def reset_session_state():
    """
    Reset semua session state ke nilai default
    """
    for key, default_value in SESSION_STATE_DEFAULTS.items():
        st.session_state[key] = default_value


def get_session_value(key, default=None):
    """
    Ambil nilai dari session state dengan safe fallback
    
    Args:
        key: Session state key
        default: Default value jika key tidak ada
    
    Returns:
        Session state value atau default
    """
    return st.session_state.get(key, default)


def set_session_value(key, value):
    """
    Set nilai session state
    
    Args:
        key: Session state key
        value: Value yang akan di-set
    """
    st.session_state[key] = value


def format_number(num, decimals=0):
    """
    Format angka dengan thousand separator
    
    Args:
        num: Number
        decimals: Jumlah desimal
    
    Returns:
        Formatted string
    """
    if decimals == 0:
        return f"{num:,.0f}"
    else:
        return f"{num:,.{decimals}f}"


def format_percentage(num, decimals=1):
    """
    Format angka sebagai persentase
    
    Args:
        num: Number (0-1)
        decimals: Jumlah desimal
    
    Returns:
        Formatted string dengan tanda %
    """
    return f"{num * 100:.{decimals}f}%"


def format_currency(num, currency="Rp"):
    """
    Format angka sebagai mata uang
    
    Args:
        num: Number
        currency: Currency symbol
    
    Returns:
        Formatted string
    """
    return f"{currency} {num:,.0f}"


def display_info_box(title, content, icon="ℹ️"):
    """
    Tampilkan info box dengan styling
    
    Args:
        title: Judul info box
        content: Isi konten
        icon: Emoji icon
    """
    st.info(f"{icon} **{title}**\n\n{content}")


def display_success_box(title, content, icon="✅"):
    """
    Tampilkan success box
    """
    st.success(f"{icon} **{title}**\n\n{content}")


def display_warning_box(title, content, icon="⚠️"):
    """
    Tampilkan warning box
    """
    st.warning(f"{icon} **{title}**\n\n{content}")


def display_error_box(title, content, icon="❌"):
    """
    Tampilkan error box
    """
    st.error(f"{icon} **{title}**\n\n{content}")


def create_download_button(df, filename, label="⬇️ Download CSV"):
    """
    Buat download button untuk DataFrame
    
    Args:
        df: DataFrame
        filename: Nama file output
        label: Label button
    
    Returns:
        Download button widget
    """
    csv = df.to_csv(index=False).encode('utf-8')
    return st.download_button(
        label=label,
        data=csv,
        file_name=filename,
        mime="text/csv"
    )


def truncate_text(text, max_length=50):
    """
    Potong text jika terlalu panjang
    
    Args:
        text: String input
        max_length: Panjang maksimal
    
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def validate_dataframe_columns(df, required_columns):
    """
    Validasi apakah DataFrame memiliki kolom yang diperlukan
    
    Args:
        df: DataFrame
        required_columns: List kolom yang diperlukan
    
    Returns:
        tuple (is_valid, missing_columns)
    """
    if df is None or df.empty:
        return False, required_columns
    
    missing = [col for col in required_columns if col not in df.columns]
    
    return len(missing) == 0, missing


def safe_divide(numerator, denominator, default=0):
    """
    Safe division dengan handling division by zero
    
    Args:
        numerator: Pembilang
        denominator: Penyebut
        default: Nilai default jika division by zero
    
    Returns:
        Result atau default
    """
    try:
        if denominator == 0:
            return default
        return numerator / denominator
    except:
        return default
