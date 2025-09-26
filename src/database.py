import psycopg2

from src.settings import DB_CONFIG


class DBManager:
    """
    Класс для управления базой данных PostgreSQL.
    Подключается к БД и предоставляет методы для работы с данными о вакансиях и компаниях.
    """

    def __init__(self):
        """
        Инициализация подключения к базе данных
        """
        self.conn = psycopg2.connect(**DB_CONFIG)
        self.conn.autocommit = True

    def create_tables(self):
        """Создание таблиц в базе данных для работодателей и вакансий"""
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS employers (
                        employer_id INTEGER PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        url VARCHAR(255),
                        description TEXT,
                        website VARCHAR(255),
                        vacancies_count INTEGER,
                        area VARCHAR(100),
                        logo_url VARCHAR(500)
                    )
                """)

                cur.execute("""
                    CREATE TABLE IF NOT EXISTS vacancies (
                        vacancy_id INTEGER PRIMARY KEY,
                        employer_id INTEGER REFERENCES employers(employer_id) ON DELETE CASCADE,
                        title VARCHAR(500) NOT NULL,
                        salary_from INTEGER,
                        salary_to INTEGER,
                        currency VARCHAR(10),
                        experience VARCHAR(100),
                        employment VARCHAR(100),
                        schedule VARCHAR(100),
                        url VARCHAR(500) NOT NULL,
                        published_date TIMESTAMP,
                        requirement TEXT,
                        responsibility TEXT,
                        area VARCHAR(100),
                        work_format VARCHAR(100),
                        department VARCHAR(255),
                        professional_roles VARCHAR(255),
                        has_test BOOLEAN DEFAULT FALSE,
                        archived BOOLEAN DEFAULT FALSE
                    )
                """)

                print("Таблицы employers и vacancies созданы успешно")

        except Exception as e:
            print(f"Ошибка при создании таблиц: {e}")