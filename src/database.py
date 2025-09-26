import os

import psycopg2
from dotenv import load_dotenv


load_dotenv()

class DBManager:
    """
    Класс для управления базой данных PostgreSQL.
    Подключается к БД и предоставляет методы для работы с данными о вакансиях и компаниях.
    """

    def __init__(self):
        """
        Инициализация подключения к базе данных
        """
        self.conn = psycopg2.connect(
            dbname=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT')
        )
        self.conn.autocommit = True