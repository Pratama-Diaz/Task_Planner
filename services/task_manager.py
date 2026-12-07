from models.task import AssignmentTask, ExamTask


class TaskManager:
    """
    Class untuk mengelola operasi CRUD tugas di database.
    ENCAPSULATION: atribut __db bersifat private.
    """

    def __init__(self, db):
        self.__db = db  # Objek DatabaseManager

    def add_task(self, task):
        """Menyimpan objek Task (Assignment/Exam) ke database."""
        # POLYMORPHISM: panggil get_details() — hasilnya beda tergantung subclass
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
                details["task_type"].lower(),      # 'assignment' atau 'exam'
                details.get("file_type"),           # None jika Exam
                details.get("exam_type")            # None jika Assignment
            )
        )

    def get_tasks(self, user_id):
        """
        Mengambil semua tugas milik user tertentu dari database,
        lalu mengubahnya menjadi list objek AssignmentTask / ExamTask.
        """
        rows = self.__db.fetchall(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY id DESC",
            (user_id,)
        )

        task_list = []
        for row in rows:
            # Rekonstruksi objek berdasarkan task_type (deserialisasi)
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
        """
        Mengubah status tugas melalui method objek Task (ENCAPSULATION).
        Memanggil mark_done() atau mark_undone(), lalu update ke database.
        """
        # Ambil data tugas dari database
        row = self.__db.fetchone(
            "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        if row is None:
            return False

        # Buat objek Task dari data database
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

        # Ubah status lewat method objek (ENCAPSULATION)
        if status == "Selesai":
            task.mark_done()
        else:
            task.mark_undone()

        # Update status baru ke database
        self.__db.execute(
            "UPDATE tasks SET status = ? WHERE id = ? AND user_id = ?",
            (task.get_status(), task_id, user_id)
        )
        return True

    def delete_task(self, task_id, user_id):
        """Menghapus tugas milik user tertentu dari database."""
        self.__db.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )

    def get_summary(self, user_id):
        """
        Menghitung ringkasan tugas milik user dari daftar objek Task.
        Return dict berisi total, selesai, belum_selesai.
        """
        # Ambil list objek tugas milik user
        tasks = self.get_tasks(user_id)

        total = len(tasks)
        selesai = 0
        for task in tasks:
            if task.get_status() == "Selesai":
                selesai = selesai + 1
        belum_selesai = total - selesai

        return {
            "total": total,
            "selesai": selesai,
            "belum_selesai": belum_selesai
        }
