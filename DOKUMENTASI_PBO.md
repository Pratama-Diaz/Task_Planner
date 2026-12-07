# 📚 DOKUMENTASI LENGKAP ARSITEKTUR & KONSEP PBO (OOP)
## Personal Task Planner — Multi-User Web App (Python + Flask + SQLite)

Dokumentasi ini disusun secara komprehensif untuk kebutuhan akademik, tugas besar, dan presentasi mata kuliah **Pemrograman Berorientasi Objek (PBO)**. Seluruh implementasi kode mematuhi kaidah arsitektur bersih (*Clean Architecture / Separation of Concerns*) dan menerapkan **4 Pilar Utama PBO** beserta konsep relasi antar-class.

---

## DAFTAR ISI
1. [Ringkasan Proyek & Arsitektur Sistem](#1-ringkasan-proyek--arsitektur-sistem)
2. [Peta Struktur File & Tanggung Jawab](#2-peta-struktur-file--tanggung-jawab)
3. [Penjelasan Lengkap 4 Pilar Utama PBO](#3-penjelasan-lengkap-4-pilar-utama-pbo)
   - [A. Abstraction (Abstraksi)](#a-abstraction-abstraksi)
   - [B. Encapsulation (Enkapsulasi)](#b-encapsulation-enkapsulasi)
   - [C. Inheritance (Pewarisan)](#c-inheritance-pewarisan)
   - [D. Polymorphism (Polimorfisme)](#d-polymorphism-polimorfisme)
4. [Konsep Desain PBO Tambahan yang Diterapkan](#4-konsep-desain-pbo-tambahan-yang-diterapkan)
   - [Relasi Objek (Association & Dependency Injection)](#relasi-objek-association--dependency-injection)
   - [Pemisahan Tanggung Jawab (Separation of Concerns / SoC)](#pemisahan-tanggung-jawab-separation-of-concerns--soc)
   - [Pola Objek-Relasional (Object Deserialization)](#pola-objek-relasional-object-deserialization)
5. [Peta Deklarasi, Instansiasi, dan Penggunaan Class](#5-peta-deklarasi-instansiasi-dan-penggunaan-class)
6. [Bedah Kode Setiap Class](#6-bedah-kode-setiap-class)
7. [Alur Eksekusi Program (End-to-End Workflow)](#7-alur-eksekusi-program-end-to-end-workflow)
   - [Alur 1: Inisialisasi Aplikasi](#alur-1-inisialisasi-aplikasi)
   - [Alur 2: Registrasi Pengguna Baru (`/register`)](#alur-2-registrasi-pengguna-baru-register)
   - [Alur 3: Login & Manajemen Session (`/login`)](#alur-3-login--manajemen-session-login)
   - [Alur 4: Menampilkan Dashboard Utama (`/`)](#alur-4-menampilkan-dashboard-utama-)
   - [Alur 5: Tambah Tugas Baru (`/tambah`)](#alur-5-tambah-tugas-baru-tambah)
   - [Alur 6: Ubah Status Tugas (`/ubah-status/<id>`)](#alur-6-ubah-status-tugas-ubah-statusid)
   - [Alur 7: Hapus Tugas (`/hapus/<id>`)](#alur-7-hapus-tugas-hapusid)
   - [Alur 8: Logout (`/logout`)](#alur-8-logout-logout)
8. [Panduan Menjawab Pertanyaan Dosen Saat Sidang/Presentasi](#8-panduan-menjawab-pertanyaan-dosen-saat-sidangpresentasi)

---

## 1. Ringkasan Proyek & Arsitektur Sistem

Aplikasi **Personal Task Planner** adalah sistem manajemen tugas berbasis web yang dirancang dengan bahasa pemrograman **Python**, framework web **Flask**, dan database relasional **SQLite (`sqlite3`)**.

Sistem ini bersifat **multi-user**, di mana setiap pengguna wajib mendaftar dan login untuk mengelola tugas masing-masing. Seluruh data tugas terisolasi secara aman per pengguna (`user_id`).

### Diagram Arsitektur Lapisan (Layered Architecture):

```
+-------------------------------------------------------------+
|              PRESENTATION LAYER (HTML + CSS)                |
|           templates/ (Jinja2) & static/style.css            |
+-------------------------------------------------------------+
                              ▲
                              │ HTTP Request / HTML Response
                              ▼
+-------------------------------------------------------------+
|             ROUTER / CONTROLLER LAYER (app.py)              |
|        Routing Flask, Session Handling, Form Validation     |
|              (TIDAK ADA LOGIKA BISNIS DI SINI)              |
+-------------------------------------------------------------+
           ▲                                       ▲
           │ Memanggil Service                     │ Memanggil Model
           ▼                                       ▼
+-----------------------+              +----------------------+
|    SERVICES LAYER     |              |     MODELS LAYER     |
|   (Logika Bisnis)     |              | (Representasi Objek) |
|                       |              |                      |
| - AuthManager         |─────────────▶| - User               |
| - TaskManager         |─────────────▶| - Task (Abstract)    |
+-----------------------+              |   ├── AssignmentTask |
           │                           |   └── ExamTask       |
           │ Menggunakan Database      +----------------------+
           ▼
+-------------------------------------------------------------+
|              DATABASE LAYER (database/)                     |
|                   DatabaseManager                           |
|        (Menangani koneksi SQLite & eksekusi query)          |
+-------------------------------------------------------------+
                              ▼
                 [ SQLite: task_planner.db ]
```

---

## 2. Peta Struktur File & Tanggung Jawab

| No | File / Direktori | Lapisan (Layer) | Tanggung Jawab Utama |
|---|---|---|---|
| 1 | `app.py` | Controller / Router | Mengatur rute URL, menerima input HTTP, memvalidasi form input, mengelola session pengguna, dan merender template HTML. **Bukan tempat logika bisnis.** |
| 2 | `database/database_manager.py` | Data Access Layer | Membuka koneksi SQLite, membuat tabel (`init_db`), menjalankan query SQL (`execute`, `fetchone`, `fetchall`). Mengenkapsulasi driver SQLite. |
| 3 | `models/user.py` | Domain Model | Merepresentasikan entitas pengguna (`User`) dengan atribut private `id`, `username`, `password_hash`, serta method verifikasi password. |
| 4 | `models/task.py` | Domain Model | Berisi abstract parent class `Task`, serta 2 subclass turunan `AssignmentTask` dan `ExamTask`. |
| 5 | `services/auth_manager.py` | Service Layer | Menangani logika autentikasi: hash password, registrasi akun, verifikasi login, dan logout. |
| 6 | `services/task_manager.py` | Service Layer | Menangani logika CRUD tugas, deserialisasi baris database menjadi objek Task, mutasi status via method objek, dan kalkulasi ringkasan statistik. |
| 7 | `templates/base.html` | Presentation Layer | Kerangka HTML utama (header, flash notification, sapaan username, tombol logout, footer). |
| 8 | `templates/login.html` | Presentation Layer | Formulir autentikasi login pengguna. |
| 9 | `templates/register.html` | Presentation Layer | Formulir registrasi akun baru. |
| 10 | `templates/index.html` | Presentation Layer | Dashboard statistik tugas, modal form tambah tugas, dan daftar kartu tugas polimorfik. |
| 11 | `static/style.css` | Styling | Tampilan antarmuka yang bersih, modern, dan responsif untuk desktop maupun perangkat mobile. |

---

## 3. Penjelasan Lengkap 4 Pilar Utama PBO

### A. Abstraction (Abstraksi)
**Konsep:** Abstraksi adalah proses menyembunyikan detail implementasi internal dan hanya menampilkan antarmuka (*interface*) penting kepada pengguna class. Dalam Python, abstraksi diwujudkan melalui modul bawaan `abc` (`ABC` dan dekorator `@abstractmethod`).

#### Implementasi pada Kode:
Di file `models/task.py`, class `Task` dideklarasikan sebagai **Abstract Class** yang mewarisi `ABC`.

```python
from abc import ABC, abstractmethod

class Task(ABC):
    def __init__(self, task_id, user_id, title, description, deadline, status="Belum Dikerjakan"):
        self.__id = task_id
        self.__user_id = user_id
        self.__title = title
        self.__description = description
        self.__deadline = deadline
        self.__status = status

    @abstractmethod
    def get_details(self):
        """Abstract method — WAJIB di-override oleh setiap subclass."""
        pass
```

#### Mengapa Perlu Abstraksi di Sini?
1. **Mencegah Instansiasi Objek Tanpa Jenis:** Dalam dunia nyata sistem ini, tidak pernah ada tugas "kosong" tanpa jenis. Setiap tugas pasti berupa *Assignment* (tugas kuliah/proyek) atau *Exam* (ujian). Dengan menjadikannya abstract, pemanggilan langsung `t = Task(...)` akan menghasilkan error:
   ```python
   TypeError: Can't instantiate abstract class Task with abstract method get_details
   ```
2. **Membuat Kontrak Wajib (*Contract Enforcement*):** Setiap class baru yang mewarisi `Task` **dipaksa** oleh Python untuk mengimplementasikan method `get_details()`. Jika lupa mengimplementasikannya, subclass tersebut tidak akan bisa dibuat objeknya.

---

### B. Encapsulation (Enkapsulasi)
**Konsep:** Enkapsulasi adalah teknik membungkus data (atribut) dan fungsi (method) dalam satu unit class, serta membatasi akses langsung dari luar class. Tujuannya adalah melindungi integritas data dari modifikasi sembarangan (*data protection*).

#### Implementasi pada Kode:
Di Python, enkapsulasi ketat diwujudkan dengan memberi awalan **dua garis bawah (`__`)** pada nama atribut (*private attribute*), yang memicu mekanisme *Name Mangling*.

#### 1. Atribut Private & Getter pada Model
Di class `Task` (`models/task.py`):
```python
class Task(ABC):
    def __init__(self, task_id, user_id, title, description, deadline, status="Belum Dikerjakan"):
        # Semua atribut di bawah ini bersifat PRIVATE
        self.__id = task_id
        self.__user_id = user_id
        self.__title = title
        self.__description = description
        self.__deadline = deadline
        self.__status = status

    # Getter methods (hanya menyediakan akses baca)
    def get_id(self):
        return self.__id

    def get_user_id(self):
        return self.__user_id

    def get_title(self):
        return self.__title

    def get_status(self):
        return self.__status
```

#### 2. Perubahan State Terkendali (Bukan Langsung Timpa Variabel)
Alih-alih mengubah status tugas secara bebas seperti `task.__status = "bebas"`, class menyediakan method eksplisit:
```python
def mark_done(self):
    """Menandai tugas sebagai selesai."""
    self.__status = "Selesai"

def mark_undone(self):
    """Menandai tugas sebagai belum dikerjakan."""
    self.__status = "Belum Dikerjakan"
```
Dengan cara ini, hanya dua nilai status yang sah (`"Selesai"` dan `"Belum Dikerjakan"`), menjaga konsistensi state objek sepanjang waktu.

#### 3. Enkapsulasi Password pada Model `User` (`models/user.py`)
Password hash tidak pernah diekspos keluar secara bebas:
```python
class User:
    def __init__(self, user_id, username, password_hash):
        self.__id = user_id
        self.__username = username
        self.__password = password_hash  # Hash tersimpan aman secara private

    def check_password(self, plain_password):
        # Membandingkan hash secara internal tanpa membuka nilai hash keluar
        return check_password_hash(self.__password, plain_password)
```

#### 4. Enkapsulasi Koneksi Database pada `DatabaseManager` (`database/database_manager.py`)
```python
class DatabaseManager:
    def __init__(self, db_path="database/task_planner.db"):
        self.__db_path = db_path
        self.__connection = None  # Koneksi database tidak dapat diotak-atik dari luar
```

---

### C. Inheritance (Pewarisan)
**Konsep:** Pewarisan memungkinkan suatu class (*child class / subclass*) untuk mewarisi karakteristik (atribut dan method) dari class lain (*parent class / superclass*). Konsep ini merepresentasikan hubungan **"IS-A"** (adalah sebuah) dan menghindari duplikasi kode (*Don't Repeat Yourself / DRY*).

#### Implementasi pada Kode:
Di file `models/task.py`:
- `AssignmentTask` **IS-A** `Task`
- `ExamTask` **IS-A** `Task`

```
                  +---------------------------+
                  |        Task (ABC)         |  <--- Parent Class
                  +---------------------------+
                  | - __id                    |
                  | - __user_id               |
                  | - __title                 |
                  | - __description           |
                  | - __deadline              |
                  | - __status                |
                  +---------------------------+
                  | + get_id()                |
                  | + mark_done()             |
                  | + get_details() (abstract)|
                  +---------------------------+
                               ▲
                               │ mewarisi (extends)
              +----------------+----------------+
              │                                 │
+-----------------------------+   +-----------------------------+
|    AssignmentTask (Task)    |   |       ExamTask (Task)       |  <--- Child Classes
+-----------------------------+   +-----------------------------+
| - __file_type               |   | - __exam_type               |
+-----------------------------+   +-----------------------------+
| + get_file_type()           |   | + get_exam_type()           |
| + get_details() (override)  |   | + get_details() (override)  |
+-----------------------------+   +-----------------------------+
```

#### Potongan Kode `AssignmentTask`:
```python
class AssignmentTask(Task):
    def __init__(self, task_id, user_id, title, description, deadline,
                 status="Belum Dikerjakan", file_type="PDF"):
        # Memanggil constructor superclass untuk atribut umum
        super().__init__(task_id, user_id, title, description, deadline, status)
        # Menambahkan atribut unik khusus tugas kuliah/kantor
        self.__file_type = file_type

    def get_file_type(self):
        return self.__file_type
```

#### Potongan Kode `ExamTask`:
```python
class ExamTask(Task):
    def __init__(self, task_id, user_id, title, description, deadline,
                 status="Belum Dikerjakan", exam_type="UTS"):
        # Memanggil constructor superclass
        super().__init__(task_id, user_id, title, description, deadline, status)
        # Menambahkan atribut unik khusus ujian
        self.__exam_type = exam_type

    def get_exam_type(self):
        return self.__exam_type
```

**Keuntungan Inheritance di Sini:**
Atribut umum seperti `id`, `user_id`, `title`, `description`, `deadline`, dan `status`, beserta seluruh method getter-nya hanya ditulis **satu kali** di class `Task`. Subclass cukup berfokus pada atribut khas masing-masing (`file_type` atau `exam_type`).

---

### D. Polymorphism (Polimorfisme)
**Konsep:** Polimorfisme (berarti "banyak bentuk") adalah kemampuan objek dari class-class yang berbeda untuk merespons pemanggilan method yang sama dengan cara masing-masing yang spesifik (*Method Overriding*).

#### Implementasi pada Kode:
Kedua subclass `AssignmentTask` dan `ExamTask` meng-override method `get_details()`.

#### 1. Implementasi Berbeda pada Subclass:
Di `AssignmentTask`:
```python
def get_details(self):
    return {
        "id": self.get_id(),
        "user_id": self.get_user_id(),
        "title": self.get_title(),
        "description": self.get_description(),
        "deadline": self.get_deadline(),
        "status": self.get_status(),
        "task_type": "Assignment",
        "file_type": self.__file_type    # Field unik Assignment
    }
```

Di `ExamTask`:
```python
def get_details(self):
    return {
        "id": self.get_id(),
        "user_id": self.get_user_id(),
        "title": self.get_title(),
        "description": self.get_description(),
        "deadline": self.get_deadline(),
        "status": self.get_status(),
        "task_type": "Exam",
        "exam_type": self.__exam_type    # Field unik Exam
    }
```

#### 2. Pemanggilan Seragam di Controller (`app.py`):
Di route `/` (`app.py`), list yang dikembalikan oleh `task_manager.get_tasks(user_id)` berisi objek campuran (`AssignmentTask` dan `ExamTask`). Router tidak perlu tahu objek apa yang sedang diproses menggunakan `if/else`:

```python
daftar_tugas = task_manager.get_tasks(user_id)

daftar_detail_tugas = []
for task in daftar_tugas:
    # DI SINI POLYMORPHISM BEKERJA:
    # Cukup panggil .get_details(), Python secara otomatis menentukan
    # apakah menjalankan get_details milik AssignmentTask atau ExamTask.
    detail = task.get_details()
    daftar_detail_tugas.append(detail)
```

#### 3. Polimorfisme Saat Menyimpan Tugas (`TaskManager.add_task`):
Di `services/task_manager.py`:
```python
def add_task(self, task):
    # Cukup panggil task.get_details() secara polimorfik
    details = task.get_details()

    self.__db.execute(
        """INSERT INTO tasks
           (user_id, title, description, deadline, status, task_type, file_type, exam_type)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            details["user_id"],
            details["title"],
            details["description"],
            details["deadline"],
            details["status"],
            details["task_type"].lower(),
            details.get("file_type"),
            details.get("exam_type")
        )
    )
```

---

## 4. Konsep Desain PBO Tambahan yang Diterapkan

### Relasi Objek (Association & Dependency Injection)
1. **Hubungan HAS-A (Agregasi / Komposisi):**
   - `AuthManager` **HAS-A** `DatabaseManager`
   - `TaskManager` **HAS-A** `DatabaseManager`
2. **Dependency Injection (DI):**
   Objek `DatabaseManager` dibuat satu kali di `app.py`, lalu "disuntikkan" (*injected*) ke dalam constructor `AuthManager` dan `TaskManager`:
   ```python
   # app.py
   db = DatabaseManager("database/task_planner.db")
   auth_manager = AuthManager(db)    # Dependency Injection
   task_manager = TaskManager(db)    # Dependency Injection
   ```
   *Manfaat:* Jika ingin mengganti database (misal ke database testing), kita cukup memasukkan instance database lain tanpa mengubah satu baris pun kode di dalam `AuthManager` atau `TaskManager`.

### Pemisahan Tanggung Jawab (Separation of Concerns / SoC)
- **Model (`models/`)**: Hanya bertanggung jawab atas struktur data dan aturan integritas entitasnya.
- **Service (`services/`)**: Menjalankan logika bisnis (validasi login, hitung ringkasan, alur transaksi data).
- **Database (`database/`)**: Hanya mengurus koneksi SQLite dan eksekusi query.
- **Router / Controller (`app.py`)**: Hanya mengurus siklus hidup HTTP (request, session, response render).

### Pola Objek-Relasional (Object Deserialization)
Database SQLite menyimpan data dalam bentuk baris tabel teks/angka mentah (*relational rows*). Method `TaskManager.get_tasks()` bertindak sebagai ORM sederhana (*Object-Relational Mapper*) yang membaca baris tabel lalu mengonversinya kembali (*deserialization*) menjadi objek PBO yang kaya perilaku (*rich domain objects*):
```python
if row["task_type"] == "assignment":
    task = AssignmentTask(...)
else:
    task = ExamTask(...)
```

---

## 5. Peta Deklarasi, Instansiasi, dan Penggunaan Class

Berikut tabel lengkap tempat deklarasi, instansiasi, dan penggunaan ke-7 class dalam proyek:

| No | Nama Class | Tempat Deklarasi File | Tempat Instansiasi (`__init__`) | Tempat Digunakan |
|---|---|---|---|---|
| 1 | `DatabaseManager` | `database/database_manager.py` | Di `app.py` baris 15: `db = DatabaseManager(...)` | Digunakan oleh `AuthManager` dan `TaskManager` untuk mengeksekusi query database. |
| 2 | `User` | `models/user.py` | Di `services/auth_manager.py` saat login berhasil (`row` database diubah jadi objek `User`). | Digunakan di `auth_manager.py` untuk `check_password()` dan di `app.py` untuk mengambil ID & username via `get_id()`, `get_username()`. |
| 3 | `Task` (Abstract) | `models/task.py` | **Tidak pernah diinstansiasi langsung** karena abstract class. | Menjadi fondasi tipe data (*Parent Class*) untuk `AssignmentTask` dan `ExamTask`. |
| 4 | `AssignmentTask` | `models/task.py` | 1. Di `app.py` (`tambah_tugas` saat `jenis_tugas == "assignment"`).<br>2. Di `services/task_manager.py` (`get_tasks` & `update_status` saat merekonstruksi data database). | Digunakan saat user membuat tugas baru tipe pengumpulan tugas, dan saat merender daftar tugas di template. |
| 5 | `ExamTask` | `models/task.py` | 1. Di `app.py` (`tambah_tugas` saat `jenis_tugas == "exam"`).<br>2. Di `services/task_manager.py` (`get_tasks` & `update_status`). | Digunakan saat user membuat tugas baru tipe ujian, dan saat merender daftar tugas di template. |
| 6 | `AuthManager` | `services/auth_manager.py` | Di `app.py` baris 18: `auth_manager = AuthManager(db)` | Digunakan di route `/register`, `/login`, dan `/logout`. |
| 7 | `TaskManager` | `services/task_manager.py` | Di `app.py` baris 19: `task_manager = TaskManager(db)` | Digunakan di route `/`, `/tambah`, `/ubah-status/<id>`, dan `/hapus/<id>`. |

---

## 6. Bedah Kode Setiap Class

### 1. `DatabaseManager` (`database/database_manager.py`)
```python
import sqlite3

class DatabaseManager:
    def __init__(self, db_path="database/task_planner.db"):
        self.__db_path = db_path
        self.__connection = None

    def connect(self):
        self.__connection = sqlite3.connect(self.__db_path)
        self.__connection.row_factory = sqlite3.Row  # Akses kolom via nama kolom

    def init_db(self):
        self.connect()
        # Tabel users
        self.__connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)
        # Tabel tasks dengan foreign key ke users(id)
        self.__connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT,
                description TEXT,
                deadline TEXT,
                status TEXT,
                task_type TEXT,
                file_type TEXT,
                exam_type TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        self.__connection.commit()
        self.__connection.close()

    def execute(self, query, params=()):
        self.connect()
        cursor = self.__connection.execute(query, params)
        self.__connection.commit()
        last_id = cursor.lastrowid
        self.__connection.close()
        return last_id

    def fetchone(self, query, params=()):
        self.connect()
        result = self.__connection.execute(query, params).fetchone()
        self.__connection.close()
        return result

    def fetchall(self, query, params=()):
        self.connect()
        results = self.__connection.execute(query, params).fetchall()
        self.__connection.close()
        return results
```

---

### 2. `User` (`models/user.py`)
```python
from werkzeug.security import check_password_hash

class User:
    def __init__(self, user_id, username, password_hash):
        self.__id = user_id
        self.__username = username
        self.__password = password_hash

    def get_id(self):
        return self.__id

    def get_username(self):
        return self.__username

    def check_password(self, plain_password):
        return check_password_hash(self.__password, plain_password)
```

---

### 3, 4, 5. `Task`, `AssignmentTask`, `ExamTask` (`models/task.py`)
```python
from abc import ABC, abstractmethod

class Task(ABC):
    def __init__(self, task_id, user_id, title, description, deadline, status="Belum Dikerjakan"):
        self.__id = task_id
        self.__user_id = user_id
        self.__title = title
        self.__description = description
        self.__deadline = deadline
        self.__status = status

    def get_id(self):
        return self.__id

    def get_user_id(self):
        return self.__user_id

    def get_title(self):
        return self.__title

    def get_description(self):
        return self.__description

    def get_deadline(self):
        return self.__deadline

    def get_status(self):
        return self.__status

    def mark_done(self):
        self.__status = "Selesai"

    def mark_undone(self):
        self.__status = "Belum Dikerjakan"

    @abstractmethod
    def get_details(self):
        pass


class AssignmentTask(Task):
    def __init__(self, task_id, user_id, title, description, deadline,
                 status="Belum Dikerjakan", file_type="PDF"):
        super().__init__(task_id, user_id, title, description, deadline, status)
        self.__file_type = file_type

    def get_file_type(self):
        return self.__file_type

    def get_details(self):
        return {
            "id": self.get_id(),
            "user_id": self.get_user_id(),
            "title": self.get_title(),
            "description": self.get_description(),
            "deadline": self.get_deadline(),
            "status": self.get_status(),
            "task_type": "Assignment",
            "file_type": self.__file_type
        }


class ExamTask(Task):
    def __init__(self, task_id, user_id, title, description, deadline,
                 status="Belum Dikerjakan", exam_type="UTS"):
        super().__init__(task_id, user_id, title, description, deadline, status)
        self.__exam_type = exam_type

    def get_exam_type(self):
        return self.__exam_type

    def get_details(self):
        return {
            "id": self.get_id(),
            "user_id": self.get_user_id(),
            "title": self.get_title(),
            "description": self.get_description(),
            "deadline": self.get_deadline(),
            "status": self.get_status(),
            "task_type": "Exam",
            "exam_type": self.__exam_type
        }
```

---

### 6. `AuthManager` (`services/auth_manager.py`)
```python
from werkzeug.security import generate_password_hash
from models.user import User

class AuthManager:
    def __init__(self, db):
        self.__db = db

    def register(self, username, password):
        existing = self.__db.fetchone(
            "SELECT id FROM users WHERE username = ?", (username,)
        )
        if existing is not None:
            return False  # Username sudah terpakai

        hashed_password = generate_password_hash(password)
        self.__db.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )
        return True

    def login(self, username, password):
        row = self.__db.fetchone(
            "SELECT id, username, password FROM users WHERE username = ?",
            (username,)
        )
        if row is None:
            return None

        # Deserialisasi ke objek User
        user = User(row["id"], row["username"], row["password"])

        if user.check_password(password):
            return user
        return None

    def logout(self):
        pass
```

---

### 7. `TaskManager` (`services/task_manager.py`)
```python
from models.task import AssignmentTask, ExamTask

class TaskManager:
    def __init__(self, db):
        self.__db = db

    def add_task(self, task):
        # Polimorfisme: task.get_details()
        details = task.get_details()
        self.__db.execute(
            """INSERT INTO tasks
               (user_id, title, description, deadline, status, task_type, file_type, exam_type)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                details["user_id"],
                details["title"],
                details["description"],
                details["deadline"],
                details["status"],
                details["task_type"].lower(),
                details.get("file_type"),
                details.get("exam_type")
            )
        )

    def get_tasks(self, user_id):
        rows = self.__db.fetchall(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY id DESC",
            (user_id,)
        )
        task_list = []
        for row in rows:
            # Deserialisasi baris database menjadi objek subclass yang sesuai
            if row["task_type"] == "assignment":
                task = AssignmentTask(
                    task_id=row["id"],
                    user_id=row["user_id"],
                    title=row["title"],
                    description=row["description"],
                    deadline=row["deadline"],
                    status=row["status"],
                    file_type=row["file_type"]
                )
            else:
                task = ExamTask(
                    task_id=row["id"],
                    user_id=row["user_id"],
                    title=row["title"],
                    description=row["description"],
                    deadline=row["deadline"],
                    status=row["status"],
                    exam_type=row["exam_type"]
                )
            task_list.append(task)
        return task_list

    def update_status(self, task_id, user_id, status):
        row = self.__db.fetchone(
            "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        if row is None:
            return False

        # Bangkitkan objek Task
        if row["task_type"] == "assignment":
            task = AssignmentTask(
                row["id"], row["user_id"], row["title"],
                row["description"], row["deadline"], row["status"],
                row["file_type"]
            )
        else:
            task = ExamTask(
                row["id"], row["user_id"], row["title"],
                row["description"], row["deadline"], row["status"],
                row["exam_type"]
            )

        # Ubah status via method enkapsulasi objek
        if status == "Selesai":
            task.mark_done()
        else:
            task.mark_undone()

        self.__db.execute(
            "UPDATE tasks SET status = ? WHERE id = ? AND user_id = ?",
            (task.get_status(), task_id, user_id)
        )
        return True

    def delete_task(self, task_id, user_id):
        self.__db.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )

    def get_summary(self, user_id):
        tasks = self.get_tasks(user_id)
        total = len(tasks)
        selesai = sum(1 for t in tasks if t.get_status() == "Selesai")
        belum_selesai = total - selesai
        return {
            "total": total,
            "selesai": selesai,
            "belum_selesai": belum_selesai
        }
```

---

## 7. Alur Eksekusi Program (End-to-End Workflow)

Berikut adalah visualisasi urutan jalannya program dari request pengguna hingga query database.

### Alur 1: Inisialisasi Aplikasi
```
Command: python app.py
   │
   ├─▶ 1. Inisialisasi Flask: app = Flask(__name__)
   ├─▶ 2. Inisialisasi Database: db = DatabaseManager("database/task_planner.db")
   ├─▶ 3. db.init_db() ──▶ Membuat tabel `users` dan `tasks` jika belum ada di SQLite
   ├─▶ 4. Inisialisasi Service:
   │        auth_manager = AuthManager(db)
   │        task_manager = TaskManager(db)
   └─▶ 5. Server berjalan di http://127.0.0.1:5000
```

---

### Alur 2: Registrasi Pengguna Baru (`/register`)
```
User (Browser)               app.py (Router)              AuthManager            DatabaseManager
     │                              │                          │                        │
     │ 1. POST /register            │                          │                        │
     │    (username, password)      │                          │                        │
     │─────────────────────────────▶│                          │                        │
     │                              │ 2. Validasi input        │                        │
     │                              │    (panjang, non-kosong) │                        │
     │                              │                          │                        │
     │                              │ 3. auth_manager.register(│                        │
     │                              │    username, password)   │                        │
     │                              │─────────────────────────▶│                        │
     │                              │                          │ 4. SELECT id FROM users│
     │                              │                          │    WHERE username = ?  │
     │                              │                          │───────────────────────▶│
     │                              │                          │◀───────────────────────│
     │                              │                          │    (Hasil: None / Ada) │
     │                              │                          │                        │
     │                              │                          │ 5. Jika belum ada:     │
     │                              │                          │    generate_password_hash()
     │                              │                          │    INSERT INTO users...│
     │                              │                          │───────────────────────▶│
     │                              │                          │                        │
     │                              │ 6. Return True / False   │                        │
     │                              │◀─────────────────────────│                        │
     │ 7. Redirect ke /login        │                          │                        │
     │    atau tampilkan error      │                          │                        │
     │◀─────────────────────────────│                          │                        │
```

---

### Alur 3: Login & Manajemen Session (`/login`)
1. Pengguna memasukkan username & password di form login HTML.
2. `app.py` menerima request POST dan meneruskan ke `auth_manager.login(username, password)`.
3. `auth_manager` melakukan query ke `users` tabel via `DatabaseManager`.
4. Jika baris ditemukan, data dibungkus menjadi objek `User(id, username, password_hash)`.
5. `auth_manager` memanggil `user.check_password(password)`.
6. Jika valid, objek `User` dikembalikan ke `app.py`.
7. `app.py` menyimpan identitas ke session Flask:
   ```python
   session["user_id"] = user.get_id()
   session["username"] = user.get_username()
   ```
8. Pengguna di-redirect ke halaman utama `/`.

---

### Alur 4: Menampilkan Dashboard Utama (`/`)
1. Pengguna mengakses URL `/`.
2. Decorator `@login_required` memeriksa apakah `"user_id"` ada di Flask `session`. Jika tidak ada, pengguna langsung diarahkan ke `/login`.
3. `app.py` meminta ringkasan statistik: `task_manager.get_summary(user_id)`.
4. `app.py` meminta daftar tugas milik user: `daftar_tugas = task_manager.get_tasks(user_id)`.
5. Di `get_tasks()`, baris tabel database dikonversi (*deserialized*) menjadi list objek `AssignmentTask` dan `ExamTask`.
6. `app.py` melakukan perulangan polimorfik:
   ```python
   daftar_detail_tugas = [task.get_details() for task in daftar_tugas]
   ```
7. Data dikirim ke template `templates/index.html` untuk dirender menjadi kartu visual.

---

### Alur 5: Tambah Tugas Baru (`/tambah`)
1. Pengguna mengisi modal form di browser:
   - Judul, Deskripsi, Deadline
   - Jenis Tugas: `Assignment` atau `Exam`
   - Field dinamis: `file_type` (jika Assignment) atau `exam_type` (jika Exam).
2. Data dikirim melalui method POST ke route `/tambah`.
3. `app.py` membuat objek turunan yang sesuai:
   ```python
   if jenis_tugas == "assignment":
       tugas_baru = AssignmentTask(task_id=None, user_id=user_id, ..., file_type=file_type)
   else:
       tugas_baru = ExamTask(task_id=None, user_id=user_id, ..., exam_type=exam_type)
   ```
4. `app.py` memanggil `task_manager.add_task(tugas_baru)`.
5. Di dalam `add_task()`, data diekstrak polimorfik via `task.get_details()`, lalu disimpan ke tabel `tasks` SQLite via `DatabaseManager`.
6. Pengguna menerima flash message "Tugas berhasil ditambahkan!" dan kembali ke halaman utama.

---

### Alur 6: Ubah Status Tugas (`/ubah-status/<id>`)
1. Pengguna mengklik tombol centang "✅ Selesai" atau "🔄 Belum Dikerjakan" di kartu tugas.
2. Request POST dikirim ke `/ubah-status/<int:task_id>` dengan parameter `status_baru`.
3. `app.py` memanggil `task_manager.update_status(task_id, user_id, status_baru)`.
4. `task_manager`:
   - Mengambil data baris tugas dari database yang cocok dengan `task_id` dan `user_id`.
   - Merekonstruksi objek `AssignmentTask` atau `ExamTask`.
   - Menjalankan mutasi status melalui method enkapsulasi:
     ```python
     if status == "Selesai":
         task.mark_done()
     else:
         task.mark_undone()
     ```
   - Menyimpan status baru objek (`task.get_status()`) kembali ke database.
5. Halaman dashboard otomatis ter-refresh dengan statistik dan status yang diperbarui.

---

### Alur 7: Hapus Tugas (`/hapus/<id>`)
1. Pengguna mengklik tombol "🗑️ Hapus" pada salah satu kartu tugas (muncul dialog konfirmasi Javascript).
2. Form mengirim POST ke `/hapus/<int:task_id>`.
3. `app.py` memanggil `task_manager.delete_task(task_id, user_id)`.
4. `task_manager` mengeksekusi query:
   ```sql
   DELETE FROM tasks WHERE id = ? AND user_id = ?
   ```
   *(Klausa `AND user_id = ?` menjamin pengguna tidak bisa menghapus tugas milik pengguna lain).*
5. Flash message muncul dan data tugas hilang dari dashboard.

---

### Alur 8: Logout (`/logout`)
1. Pengguna mengklik tombol "Logout" di kanan atas header.
2. `app.py` memanggil `auth_manager.logout()`.
3. Flask session dibersihkan secara total: `session.clear()`.
4. Pengguna dialihkan kembali ke `/login`.

---

## 8. Panduan Menjawab Pertanyaan Dosen Saat Sidang/Presentasi

| Pertanyaan Dosen | Jawaban Singkat, Tepat, & Berbobot Mahasiswa |
|---|---|
| **"Di mana letak Abstraksi pada proyek Anda?"** | "Di class `Task` (`models/task.py`), Pak/Bu. Class `Task` mewarisi `ABC` dan memiliki `@abstractmethod def get_details(self)`. Objek `Task` tidak bisa diinstansiasi langsung karena sistem kami mewajibkan tugas berupa `AssignmentTask` atau `ExamTask`." |
| **"Bagaimana Anda menerapkan Enkapsulasi?"** | "Semua atribut pada seluruh class diawali double underscore (`__`), misalnya `__status` dan `__password`. Atribut tidak dapat diakses langsung dari luar dan dilindungi oleh *Name Mangling* Python. Akses baca hanya melalui *getter*, dan perubahan status wajib melalui method `mark_done()` atau `mark_undone()`, bukan dengan menimpa nilai secara manual." |
| **"Di mana letak Pewarisan (Inheritance)?"** | "`AssignmentTask` dan `ExamTask` mewarisi parent class `Task`. Di constructor subclass, kami memanggil `super().__init__(...)` untuk menginisialisasi atribut umum (ID, judul, deadline), lalu menambahkan atribut khusus subclass seperti `__file_type` dan `__exam_type`." |
| **"Di mana Polimorfisme terjadi di aplikasi ini?"** | "Polimorfisme terjadi pada method `get_details()`. Method ini dioverride oleh `AssignmentTask` (menambahkan `file_type`) dan `ExamTask` (menambahkan `exam_type`). Di `app.py` saat menampilkan dashboard, kami melakukan looping terhadap daftar tugas dan memanggil `task.get_details()` secara seragam tanpa perlu percabangan `if/else` untuk memeriksa jenis objeknya." |
| **"Mengapa Anda tidak menaruh query SQL langsung di `app.py`?"** | "Untuk menerapkan prinsip *Separation of Concerns* (Pemisahan Tanggung Jawab). `app.py` hanya bertindak sebagai Controller/Router. Semua akses data dikelola oleh `DatabaseManager`, dan logika manipulasi data dikelola oleh `TaskManager` dan `AuthManager`. Hal ini membuat kode modular, rapi, dan mudah diuji." |
| **"Bagaimana Anda memastikan keamanan data antar-user?"** | "Setiap query di `TaskManager` (baik select, update, maupun delete) selalu menyertakan filter `WHERE user_id = ?` yang diambil langsung dari data sesi login (`session['user_id']`), sehingga user A tidak akan pernah bisa melihat atau mengubah tugas user B." |

