"""
Konfigurasi Global untuk Aplikasi Bundling
"""

# ==================== APP CONFIG ====================
APP_TITLE = "Sistem Rekomendasi Product Bundling"
APP_SUBTITLE = "Metode: Kategori-First (FP-Growth) + AHP + TOPSIS"
PAGE_ICON = "🎯"

# ==================== DEFAULT PARAMETERS ====================
DEFAULT_MIN_SUPPORT_CAT = 0.01
DEFAULT_MIN_CONFIDENCE = 0.3
DEFAULT_PERCENTILE_FAST = 75
DEFAULT_PERCENTILE_SLOW = 25
DEFAULT_MAX_PER_CATEGORY = 3

# ==================== AHP CONFIG ====================
# Default weights untuk bundling criteria
DEFAULT_AHP_WEIGHTS_BUNDLING = [0.3125, 0.25, 0.25, 0.1875]

# Kriteria bundling
BUNDLING_CRITERIA = [
    'Category Support',
    'Category Confidence', 
    'Category Lift',
    'Total Margin'
]

# AHP Scale options
AHP_SCALE_OPTIONS = {
    "1 - Sama penting": 1,
    "2": 2,
    "3 - Sedikit lebih penting": 3,
    "4": 4,
    "5 - Lebih penting": 5,
    "6": 6,
    "7 - Jauh lebih penting": 7,
    "8": 8,
    "9 - Mutlak lebih penting": 9
}

# Random Index untuk konsistensi AHP
RI_VALUES = {
    1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12,
    6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49
}

# ==================== DATA CONFIG ====================
# Format data yang didukung
SUPPORTED_FORMATS = ['csv', 'xlsx', 'xls']

# Mapping kolom format baru ke standar
COLUMN_MAPPING = {
    'No Faktur': 'FAKTUR',
    'Nama Produk': 'NAMA PRODUK',
    'Harga Modal': 'HARGA POKOK',
    'Harga Jual': 'HARGA JUAL',
    'Qty': 'QTY',
    'Kategori Baru': 'KATEGORI',
    'Nama Mentah': 'NAMA MENTAH'
}

# Kolom wajib
REQUIRED_COLUMNS = ['FAKTUR', 'NAMA PRODUK', 'QTY', 'KATEGORI']

# Kolom opsional untuk harga
PRICE_COLUMNS = ['HARGA JUAL', 'HARGA POKOK']

# ==================== MINING CONFIG ====================
# Minimum item count untuk basket
MIN_ITEM_COUNT = 5

# ==================== DISPLAY CONFIG ====================
# Jumlah data preview
PREVIEW_ROWS = 20
TOP_N_DISPLAY = 10

# Kolom yang ditampilkan untuk bundling raw
DISPLAY_COLS_RAW = [
    'Kategori_A', 'Produk_A', 'Speed_A',
    'Kategori_B', 'Produk_B', 'Speed_B',
    'Category_Support', 'Category_Confidence',
    'Category_Lift', 'Total_Margin', 'Strategy'
]

# Kolom yang ditampilkan untuk bundling ranked
DISPLAY_COLS_RANKED = [
    'Rank', 'Kategori_A', 'Produk_A', 'Speed_A',
    'Kategori_B', 'Produk_B', 'Speed_B',
    'Topsis_Score', 'Category_Support', 'Category_Confidence',
    'Category_Lift', 'Total_Margin', 'Strategy'
]

# ==================== SESSION STATE KEYS ====================
SESSION_STATE_DEFAULTS = {
    'df': None,
    'basket_bool': None,
    'product_stats': None,
    'df_ranked': None,
    'df_ranked_fast': None,
    'df_ranked_slow': None,
    'df_ranked_fastslow': None,
    'ahp_weights_bundling': None,
    'df_for_info': None,
    'likert_ratings': {},
    'df_bundles_catfirst': None,
    'df_bundles_ranked': None,
    'cat_pairs': None,
    'classification': None,
    'fpgrowth_done': False,
    'topsis_done': False,
    'show_manual_bundling': False,
    'cr_bundling': None,
    'lambda_bundling': None
}

# ==================== VISUALIZATION CONFIG ====================
CHART_COLORS = {
    'primary': '#1f77b4',
    'secondary': '#ff7f0e',
    'palette': 'viridis'
}

FIGURE_SIZE_LARGE = (12, 6)
FIGURE_SIZE_MEDIUM = (8, 5)
