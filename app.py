from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
from datetime import datetime

from database.database_manager import DatabaseManager
from services.auth_manager import AuthManager
from services.task_manager import TaskManager
from models.task import AssignmentTask, ExamTask

# Inisialisasi Flask
app = Flask(__name__)
app.secret_key = "personal-task-planner-secret-key"

# Inisialisasi database dan service
db = DatabaseManager("database/task_planner.db")
db.init_db()

auth_manager = AuthManager(db)
task_manager = TaskManager(db)


# ========== DECORATOR: Login Required ==========
# Fungsi bantu agar user yang belum login otomatis diarahkan ke /login

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ========== ROUTE: Register ==========

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        # Validasi input
        if username == "" or password == "":
            flash("Username dan password tidak boleh kosong.", "error")
            return redirect(url_for("register"))

        if len(password) < 4:
            flash("Password minimal 4 karakter.", "error")
            return redirect(url_for("register"))

        # Panggil AuthManager untuk registrasi
        berhasil = auth_manager.register(username, password)

        if berhasil:
            flash("Registrasi berhasil! Silakan login.", "success")
            return redirect(url_for("login"))
        else:
            flash("Username sudah digunakan. Silakan pilih username lain.", "error")
            return redirect(url_for("register"))

    return render_template("register.html")


# ========== ROUTE: Login ==========

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == "" or password == "":
            flash("Username dan password tidak boleh kosong.", "error")
            return redirect(url_for("login"))

        # Panggil AuthManager untuk verifikasi login
        user = auth_manager.login(username, password)

        if user is not None:
            # Simpan info user ke Flask session
            session["user_id"] = user.get_id()
            session["username"] = user.get_username()
            flash("Login berhasil! Selamat datang, " + user.get_username() + ".", "success")
            return redirect(url_for("halaman_utama"))
        else:
            flash("Username atau password salah.", "error")
            return redirect(url_for("login"))

    return render_template("login.html")


# ========== ROUTE: Logout ==========

@app.route("/logout")
def logout():
    auth_manager.logout()
    session.clear()
    flash("Anda telah logout.", "success")
    return redirect(url_for("login"))


# ========== ROUTE: Halaman Utama (Dashboard) ==========

@app.route("/")
@login_required
def halaman_utama():
    user_id = session["user_id"]

    # Ambil ringkasan tugas dari TaskManager
    summary = task_manager.get_summary(user_id)

    # Ambil daftar objek tugas milik user
    daftar_tugas = task_manager.get_tasks(user_id)

    # POLYMORPHISM: panggil get_details() secara seragam
    # Python otomatis memilih versi yang tepat (Assignment atau Exam)
    daftar_detail_tugas = []
    for task in daftar_tugas:
        detail = task.get_details()
        daftar_detail_tugas.append(detail)

    return render_template(
        "index.html",
        summary=summary,
        tasks=daftar_detail_tugas
    )


# ========== ROUTE: Tambah Tugas ==========

@app.route("/tambah", methods=["POST"])
@login_required
def tambah_tugas():
    user_id = session["user_id"]

    # Ambil data dari formulir
    judul = request.form.get("judul", "").strip()
    deskripsi = request.form.get("deskripsi", "").strip()
    deadline = request.form.get("deadline", "").strip()
    jenis_tugas = request.form.get("jenis_tugas", "").strip()

    # Validasi input
    if judul == "":
        flash("Judul tugas tidak boleh kosong.", "error")
        return redirect(url_for("halaman_utama"))

    if deskripsi == "":
        flash("Deskripsi tugas tidak boleh kosong.", "error")
        return redirect(url_for("halaman_utama"))

    if deadline == "":
        flash("Deadline tidak boleh kosong.", "error")
        return redirect(url_for("halaman_utama"))

    try:
        datetime.strptime(deadline, "%Y-%m-%d")
    except ValueError:
        flash("Format deadline tidak valid.", "error")
        return redirect(url_for("halaman_utama"))

    if jenis_tugas not in ["assignment", "exam"]:
        flash("Jenis tugas harus Assignment atau Exam.", "error")
        return redirect(url_for("halaman_utama"))

    # Buat objek tugas sesuai jenis yang dipilih
    if jenis_tugas == "assignment":
        file_type = request.form.get("file_type", "PDF").strip()
        if file_type == "":
            file_type = "PDF"
        tugas_baru = AssignmentTask(
            task_id=None, user_id=user_id,
            title=judul, description=deskripsi,
            deadline=deadline, file_type=file_type
        )
    else:
        exam_type = request.form.get("exam_type", "UTS").strip()
        if exam_type == "":
            exam_type = "UTS"
        tugas_baru = ExamTask(
            task_id=None, user_id=user_id,
            title=judul, description=deskripsi,
            deadline=deadline, exam_type=exam_type
        )

    # Simpan ke database via TaskManager
    task_manager.add_task(tugas_baru)

    flash("Tugas berhasil ditambahkan!", "success")
    return redirect(url_for("halaman_utama"))


# ========== ROUTE: Ubah Status Tugas ==========

@app.route("/ubah-status/<int:task_id>", methods=["POST"])
@login_required
def ubah_status(task_id):
    user_id = session["user_id"]
    status_baru = request.form.get("status_baru", "")

    # Update status melalui TaskManager (ENCAPSULATION: lewat mark_done/mark_undone)
    berhasil = task_manager.update_status(task_id, user_id, status_baru)

    if berhasil:
        flash("Status tugas berhasil diubah.", "success")
    else:
        flash("Tugas tidak ditemukan.", "error")

    return redirect(url_for("halaman_utama"))


# ========== ROUTE: Hapus Tugas ==========

@app.route("/hapus/<int:task_id>", methods=["POST"])
@login_required
def hapus_tugas(task_id):
    user_id = session["user_id"]

    # Hapus tugas via TaskManager (hanya milik user sendiri)
    task_manager.delete_task(task_id, user_id)

    flash("Tugas berhasil dihapus.", "success")
    return redirect(url_for("halaman_utama"))


# ========== Jalankan Aplikasi ==========

if __name__ == "__main__":
    app.run(debug=True, port=5000)
