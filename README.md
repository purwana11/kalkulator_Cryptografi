# Kalkulator Kriptografi Klasik - Tugas 1

Aplikasi web simulasi kriptografi klasik menggunakan Python Flask. Mendukung Caesar Cipher, Vigenere Cipher, Affine Cipher, Hill Cipher, dan Playfair Cipher.

## Fitur

- Enkripsi dan dekripsi untuk 5 algoritma klasik
- Input teks dengan huruf besar/kecil, spasi, dan tanda baca pada algoritma yang relevan
- Validasi input dan pesan error yang ramah pengguna
- Tampilan rumus dan langkah perhitungan detail
- Visualisasi matriks Hill dan tabel 5x5 Playfair
- Riwayat enkripsi/dekripsi berbasis session
- UI modern dengan Bootstrap 5, responsif, dan dark/light mode

## Cara Menjalankan Lokal

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```

Buka `http://127.0.0.1:5000` di browser.

## Input Contoh

- Caesar: shift `3`
- Vigenere: keyword `KUNCI`
- Affine: `a=5`, `b=8`
- Hill 2x2: `3 3 2 5`
- Hill 3x3: `6 24 1 13 16 10 20 17 15`
- Playfair: keyword `MONARCHY`

## Struktur Project

```text
kripto_calculator/
├── app.py
├── requirements.txt
├── templates/
│   └── index.html
└── static/
    ├── css/style.css
    └── js/main.js
```

## Catatan Deploy

Untuk deliverable tugas, deploy aplikasi ke layanan seperti Render, Railway, PythonAnywhere, atau VPS, lalu hubungkan ke domain custom `.my.id`. Tambahkan link GitHub, domain, dan video demo ke laporan.
