from werkzeug.security import check_password_hash


class User:
    """
    Class yang merepresentasikan satu akun pengguna.
    ENCAPSULATION: semua atribut private, diakses lewat getter.
    """

    def __init__(self, user_id, username, password_hash):
        # Atribut private
        self.__id = user_id
        self.__username = username
        self.__password = password_hash  # Sudah dalam bentuk hash

    def get_id(self):
        """Mengembalikan ID user."""
        return self.__id

    def get_username(self):
        """Mengembalikan username."""
        return self.__username

    def check_password(self, plain_password):
        """Memverifikasi password plain terhadap hash yang tersimpan."""
        return check_password_hash(self.__password, plain_password)

