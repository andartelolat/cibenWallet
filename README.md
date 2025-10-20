# Ciben Wallet

Ciben Wallet adalah aplikasi web bergaya Google Wallet untuk menyimpan kartu dan dokumen penting secara aman. Dibangun dengan **Flask**, **Tailwind CSS**, dan **Alpine.js**, aplikasi ini menghadirkan UI glassmorphism modern, dukungan mode gelap, serta pengalaman pengguna yang responsif di desktop maupun mobile.

## Fitur Utama

- **Autentikasi**: Login via API AWS, registrasi lokal opsional, dan proteksi session.
- **Dashboard Ringkasan**: Statistik kartu dan dokumen, kartu/dokumen terbaru dengan tampilan kartu fisik.
- **Manajemen Kartu**:
  - CRUD lengkap dengan pencarian dan filter.
  - Masking nomor otomatis.
  - Upload foto kartu (per-user storage, file validation).
- **Manajemen Dokumen**:
  - Upload PDF/gambar hingga 15 MB, generate thumbnail sederhana untuk gambar.
  - Filter berdasar kategori dan pencarian judul/deskripsi.
  - Download dan preview file langsung.
- **UI Modern**:
  - Glassmorphism, gradien warna slate/indigo/emerald.
  - Grid responsif, modal, toast notifikasi, dan dark mode toggle.
- **Keamanan Dasar**:
  - CSRF protection, validasi MIME whitelist, penyimpanan file per pengguna.

## Struktur Proyek

```
cibenWallet/
├── app.py
├── config.py
├── extensions.py
├── models/
├── forms/
├── blueprints/
│   ├── auth/
│   ├── dashboard/
│   ├── cards/
│   └── documents/
├── templates/
├── static/
├── uploads/          # dibuat otomatis saat runtime
└── requirements.txt
```

## Prasyarat

- Python 3.11 (disarankan) atau 3.10/3.12.
- Virtual environment (venv, pipenv, poetry, dll.).

## Cara Menjalankan Secara Lokal

1. **Kloning & masuk ke direktori proyek**
   ```bash
   git clone <repo-url>
   cd cibenWallet
   ```

2. **Buat dan aktifkan virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows PowerShell
   # source .venv/bin/activate   # macOS/Linux
   ```

3. **Instal dependensi**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set environment variable (opsional)**  
   Anda bisa mengisi file `.env` atau langsung men-set variabel berikut:
   - `SECRET_KEY` – jika ingin mengganti default.
   - `DATABASE_URL` – bila ingin memakai database selain SQLite.
   - `REMOTE_LOGIN_URL` – override endpoint login AWS jika diperlukan.

5. **Inisialisasi database**
   ```bash
   flask db init         # sekali saja
   flask db migrate -m "init schema"
   flask db upgrade
   ```
   Setiap kali ada perubahan model (misalnya foto kartu):
   ```bash
   flask db migrate -m "add card image"
   flask db upgrade
   ```

6. **Jalankan aplikasi**
   ```bash
   flask run
   ```
   Aplikasi tersedia di http://localhost:5000.

## Testing & Pengembangan

- Tambahkan unit/integration test sesuai kebutuhan (belum disediakan).
- Gunakan `flask shell` untuk interaksi langsung dengan model.
- File statis mengandalkan CDN Tailwind; untuk produksi bisa diganti dengan build Tailwind mandiri.

## Deployment Singkat

1. Pastikan variabel lingkungan produksi: `SECRET_KEY`, `DATABASE_URL`, `REMOTE_LOGIN_URL`.
2. Konfigurasikan server WSGI (Gunicorn/uwsgi) dan reverse proxy (Nginx/Apache).
3. Pastikan folder `uploads/` memiliki izin tulis untuk user aplikasi.
4. Lindungi endpoint login terhadap brute force dengan rate limiting (mis. Flask-Limiter) jika diperlukan.

## Lisensi

Proyek ini dirilis menggunakan lisensi MIT. Lihat berkas [LICENSE](LICENSE) untuk detail.
