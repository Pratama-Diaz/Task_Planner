from abc import ABC, abstractmethod

# ABSTRACTION: Task adalah abstract class
# langsung. Setiap subclass wajib implementasi get_details().

class Task(ABC):
    """Abstract class yang menjadi parent untuk semua jenis tugas."""

    def __init__(self, task_id, user_id, title, description, deadline, status="Belum Dikerjakan"):
        # ENCAPSULATION: semua atribut private
        self.__id = task_id
        self.__user_id = user_id
        self.__title = title
        self.__description = description
        self.__deadline = deadline
        self.__status = status

    # Getter methods (Encapsulation)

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

    # Method untuk ubah status (Encapsulation Setter) 

    def mark_done(self):
        """Menandai tugas sebagai selesai."""
        self.__status = "Selesai"

    def mark_undone(self):
        """Menandai tugas sebagai belum dikerjakan."""
        self.__status = "Belum Dikerjakan"

    @abstractmethod
    def get_details(self):
        pass


# INHERITANCE: AssignmentTask mewarisi semua atribut dan method dari Task.
# POLYMORPHISM: get_details() di-override dengan detail khusus Assignment.

class AssignmentTask(Task):
    """Subclass Task untuk tugas bertipe pengerjaan/pengumpulan."""

    def __init__(self, task_id, user_id, title, description, deadline,status="Belum Dikerjakan", file_type="PDF"):
        super().__init__(task_id, user_id, title, description, deadline, status)
        self.__file_type = file_type  # Atribut tambahan private

    def get_file_type(self):
        return self.__file_type

    def get_details(self):
        """Override — mengembalikan dictionary detail tugas Assignment."""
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


# INHERITANCE: ExamTask mewarisi Task.
# POLYMORPHISM: get_details() di-override dengan detail khusus Exam.

class ExamTask(Task):
    """Subclass Task untuk tugas bertipe ujian."""

    def __init__(self, task_id, user_id, title, description, deadline,status="Belum Dikerjakan", exam_type="UTS"):
        super().__init__(task_id, user_id, title, description, deadline, status)
        self.__exam_type = exam_type  # Atribut tambahan private

    def get_exam_type(self):
        return self.__exam_type

    def get_details(self):
        """Override — mengembalikan dictionary detail tugas Exam."""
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
