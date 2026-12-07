import sqlite3


class DatabaseManager:
    """
    Class untuk mengelola koneksi dan operasi database SQLite.
    Semua akses ke database dilakukan melalui class ini.
    """

    def __init__(self, db_path="database/task_planner.db"):
        # ENCAPSULATION: atribut private dengan double underscore
        self.__db_path = db_path
        self.__connection = None

    def connect(self):
        """Membuka koneksi ke database SQLite."""
        self.__connection = sqlite3.connect(self.__db_path)
        # Agar hasil query bisa diakses seperti dictionary
        self.__connection.row_factory = sqlite3.Row

    def init_db(self):
        """Membuat tabel users dan tasks jika belum ada."""
        self.connect()

        # Tabel users untuk menyimpan data akun pengguna
        self.__connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        # Tabel tasks untuk menyimpan data tugas milik setiap user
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
        """Menjalankan query INSERT, UPDATE, atau DELETE."""
        self.connect()
        cursor = self.__connection.execute(query, params)
        self.__connection.commit()
        last_id = cursor.lastrowid
        self.__connection.close()
        return last_id

    def fetchone(self, query, params=()):
        """Menjalankan query dan mengembalikan satu baris hasil."""
        self.connect()
        result = self.__connection.execute(query, params).fetchone()
        self.__connection.close()
        return result

    def fetchall(self, query, params=()):
        """Menjalankan query dan mengembalikan semua baris hasil."""
        self.connect()
        results = self.__connection.execute(query, params).fetchall()
        self.__connection.close()
        return results

