from werkzeug.security import generate_password_hash
from models.user import User


class AuthManager:
    """
    Class untuk mengelola registrasi, login, dan logout user.
    ENCAPSULATION: atribut __db bersifat private.
    """

    def __init__(self, db):
        self.__db = db  

    def register(self, username, password):
        """
        Mendaftarkan user baru. Password di-hash sebelum disimpan.
        Return True jika berhasil, False jika username sudah ada.
        """
        # Cek apakah username sudah terdaftar
        existing = self.__db.fetchone(
            "SELECT id FROM users WHERE username = ?", (username,)
        )
        if existing is not None:
            return False

        # Hash password lalu simpan ke database
        hashed_password = generate_password_hash(password)
        self.__db.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )
        return True

    def login(self, username, password):
        """
        Memverifikasi kredensial login.
        Return objek User jika berhasil, None jika gagal.
        """
        row = self.__db.fetchone(
            "SELECT id, username, password FROM users WHERE username = ?",
            (username,)
        )
        if row is None:
            return None

        # Buat objek User dari data database
        user = User(row["id"], row["username"], row["password"])

        # Verifikasi password menggunakan method objek User (ENCAPSULATION)
        if user.check_password(password):
            return user

        return None

    def logout(self):
        """Logout — di Flask, session dibersihkan di app.py."""
        pass

