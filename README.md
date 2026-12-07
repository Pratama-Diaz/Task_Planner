# Personal Task Planner

Aplikasi web manajemen tugas pribadi multi-user berbasis **Python**, **Flask**, dan **SQLite**. Proyek ini dibangun dengan arsitektur berorientasi objek (OOP) yang memisahkan layer routing, business logic, domain model, akses database, dan antarmuka web.

Untuk penjelasan teknis mendetail mengenai konsep PBO, diagram alur, dan implementasi kode per kelas, lihat [DOKUMENTASI_PBO.md](./DOKUMENTASI_PBO.md).

---

## Fitur Utama

- **Autentikasi Multi-User**: Registrasi, login, manajemen session Flask, dan logout dengan password hashing menggunakan `werkzeug.security`.
- **Isolasi Data Pengguna**: Setiap pengguna hanya dapat melihat, menambah, mengubah status, dan menghapus tugas miliknya sendiri.
- **Tugas Polimorfik**:
  - `AssignmentTask`: tugas pengerjaan/pengumpulan dengan tipe file (`PDF`, `Word`, `ZIP`, `Lainnya`).
  - `ExamTask`: jadwal ujian dengan kategori ujian (`Quiz`, `UTS`, `UAS`).
- **Dashboard & Pelacakan Progres**: Ringkasan jumlah total tugas, tugas selesai, tugas belum selesai, serta progress bar penyelesaian.
- **Filter, Pencarian, dan Pengurutan**: Filter berdasarkan status (`Semua`, `Aktif`, `Selesai`) atau tipe (`Assignment`, `Exam`), pencarian instan, pengurutan berdasarkan tanggal terbaru, deadline, atau judul, serta indikator status tenggat waktu.
- **Interaksi Cepat**: Shortcut keyboard (`N` untuk membuka form tambah tugas, `/` untuk fokus pencarian, `Esc` untuk menutup modal), preset tanggal deadline, dan modal konfirmasi sebelum menghapus tugas.
- **Penyimpanan SQLite Otomatis**: Database `database/task_planner.db` beserta tabel `users` dan `tasks` dibuat otomatis saat aplikasi dijalankan pertama kali.

---

## Teknologi

- **Backend**: Python 3.8+, Flask (`3.1.0`), Werkzeug Security
- **Database**: SQLite3 (`sqlite3` bawaan Python)
- **Frontend**: Jinja2 Templates, CSS3, Vanilla JavaScript

---

## Struktur Proyek

```text
personal-task-planner/
├── app.py                      # Entry point Flask, routing, dan session guard
├── requirements.txt            # Daftar dependensi Python (Flask==3.1.0)
├── README.md                   # Dokumentasi proyek dan panduan menjalankan aplikasi
├── DOKUMENTASI_PBO.md          # Penjelasan teknis konsep PBO dan alur sistem
│
├── database/
│   ├── __init__.py
│   └── database_manager.py     # Class DatabaseManager untuk koneksi dan query SQLite
│
├── models/
│   ├── __init__.py
│   ├── user.py                 # Class User (model akun pengguna)
│   └── task.py                 # Abstract class Task, AssignmentTask, dan ExamTask
│
├── services/
│   ├── __init__.py
│   ├── auth_manager.py         # Class AuthManager untuk registrasi dan autentikasi
│   └── task_manager.py         # Class TaskManager untuk CRUD dan ringkasan tugas
│
├── templates/
│   ├── base.html               # Layout utama, topbar, dan notifikasi toast
│   ├── login.html              # Halaman login
│   ├── register.html           # Halaman registrasi
│   └── index.html              # Dashboard utama, daftar tugas, dan modal form
│
└── static/
    ├── style.css               # Stylesheet utama
    └── app.js                  # Interaksi UI (modal, filter, pencarian, deadline, shortcut)
```

---

## Penerapan Konsep PBO

- **Abstraction** (`models/task.py`): `Task` merupakan abstract base class (`abc.ABC`) dengan abstract method `get_details()`, sehingga hanya subclass spesifik (`AssignmentTask` atau `ExamTask`) yang dapat diinstansiasi.
- **Encapsulation** (`models/`, `services/`, `database/`): Atribut internal disimpan sebagai atribut private (`__title`, `__status`, `__password`, `__db`, dll.) dan diakses atau dimodifikasi melalui method terkontrol seperti `mark_done()`, `mark_undone()`, dan `check_password()`.
- **Inheritance** (`models/task.py`): `AssignmentTask` dan `ExamTask` mewarisi `Task` dan menggunakan `super().__init__(...)` sambil menambahkan atribut spesifik masing-masing (`__file_type` dan `__exam_type`).
- **Polymorphism** (`models/task.py`, `app.py`, `services/task_manager.py`): Kedua subclass meng-override `get_details()` dengan struktur detail yang berbeda namun diproses secara seragam oleh `app.py` dan template.

---

## Cara Menjalankan

### Prasyarat

- Python **3.8** atau lebih baru
- `pip`

### Langkah Instalasi & Menjalankan

1. **Clone repository dan masuk ke folder proyek:**

   ```bash
   git clone <URL_REPOSITORY_ANDA>
   cd personal-task-planner
   ```

2. **Buat dan aktifkan virtual environment (disarankan):**

   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependensi:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan server Flask:**

   ```bash
   python app.py
   ```

5. **Buka aplikasi di browser:**

   ```text
   http://127.0.0.1:5000
   ```

   Saat pertama kali dijalankan, `DatabaseManager.init_db()` otomatis membuat file `database/task_planner.db`. Anda akan diarahkan ke halaman login — pilih **Buat akun baru** untuk mendaftarkan akun pertama.

---

## Ringkasan Route Aplikasi

| Route | Method | Deskripsi |
| --- | --- | --- |
| `/` | `GET` | Halaman dashboard utama (memerlukan login) |
| `/register` | `GET`, `POST` | Halaman dan proses registrasi akun baru |
| `/login` | `GET`, `POST` | Halaman dan proses autentikasi pengguna |
| `/logout` | `GET` | Menghapus session aktif dan mengarahkan ke halaman login |
| `/tambah` | `POST` | Menambahkan tugas `assignment` atau `exam` baru |
| `/ubah-status/<task_id>` | `POST` | Mengubah status tugas (`Selesai` / `Belum Dikerjakan`) |
| `/hapus/<task_id>` | `POST` | Menghapus tugas milik pengguna yang sedang login |
