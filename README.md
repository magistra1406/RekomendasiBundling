# 🎯 Sistem Rekomendasi Product Bundling

Aplikasi Streamlit untuk rekomendasi product bundling menggunakan metode:
- **FP-Growth** untuk mining kategori
- **AHP** untuk pembobotan kriteria
- **TOPSIS** untuk ranking bundling

## 📁 Struktur Folder

```
bundling_app/
├── main.py                 # Entry point aplikasi
├── config.py              # Konfigurasi global
├── pages/
│   ├── __init__.py
│   ├── 1_fpgrowth.py      # Tahap 1: Generate Bundling
│   └── 2_topsis.py        # Tahap 2: Ranking dengan TOPSIS
├── modules/
│   ├── __init__.py
│   ├── ahp.py             # Fungsi AHP
│   ├── topsis.py          # Fungsi TOPSIS
│   ├── data_loader.py     # Load & validasi data
│   ├── mining.py          # FP-Growth & kategori analysis
│   └── utils.py           # Helper functions
├── components/
│   ├── __init__.py
│   ├── sidebar.py         # Sidebar UI
│   └── visualizations.py  # Grafik & charts
└── requirements.txt       # Dependencies

```

## 🚀 Cara Menjalankan

```bash
# Install dependencies
pip install -r requirements.txt

# Jalankan aplikasi
streamlit run main.py
```

## 📊 Format Data

Aplikasi mendukung 2 format:

**Format Baru:**
```
No Faktur | Nama Produk | Harga Modal | Harga Jual | Qty | Kategori Baru
```

**Format Lama:**
```
FAKTUR | NAMA PRODUK | HARGA POKOK | HARGA JUAL | QTY | KATEGORI
```

## 🔧 Fitur Utama

1. **Auto-detect format data**
2. **Mining kategori dengan FP-Growth**
3. **Klasifikasi Fast/Slow Moving**
4. **Pembobotan AHP (manual atau default)**
5. **Ranking TOPSIS**
6. **Diversifikasi hasil**
7. **Export CSV**

## 📝 Developer Notes

- Session state management untuk menjaga state antar pages
- Lazy loading untuk performa optimal
- Modular design untuk maintainability
