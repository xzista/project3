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

    def close_connection(self):
        """Закрывает соединение с базой данных"""
        if self.conn:
            self.conn.close()

    def create_tables(self):
        """Создание таблиц в базе данных для работодателей и вакансий"""
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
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
                """
                )

                cur.execute(
                    """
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
                """
                )

                print("Таблицы employers и vacancies созданы успешно")

        except Exception as e:
            print(f"Ошибка при создании таблиц: {e}")

    def insert_employer(self, employer_data: dict):
        """
        Добавление или обновление данных о работодателе из JSON
        """
        try:
            logo_urls = employer_data.get("logo_urls", {})
            logo_url = logo_urls.get("original", "") if logo_urls else ""

            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO employers (
                        employer_id, name, url, description, website, 
                        vacancies_count, area, logo_url
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (employer_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    url = EXCLUDED.url,
                    description = EXCLUDED.description,
                    website = EXCLUDED.website,
                    vacancies_count = EXCLUDED.vacancies_count,
                    area = EXCLUDED.area,
                    logo_url = EXCLUDED.logo_url
                """,
                    (
                        employer_data.get("id"),
                        employer_data.get("name"),
                        employer_data.get("alternate_url"),
                        employer_data.get("description", ""),
                        employer_data.get("site_url", ""),
                        employer_data.get("open_vacancies", 0),
                        (
                            employer_data.get("area", {}).get("name", "")
                            if employer_data.get("area")
                            else ""
                        ),
                        logo_url,
                    ),
                )
            print(f"Работодатель {employer_data.get('name')} добавлен/обновлен")

        except Exception as e:
            print(
                f"Ошибка при добавлении работодателя {employer_data.get('name')}: {e}"
            )

    def insert_vacancy(self, vacancy_data: dict):
        """
        Добавление или обновление данных о вакансии из JSON
        """
        try:
            salary = vacancy_data.get("salary", {})
            employer = vacancy_data.get("employer", {})
            experience = vacancy_data.get("experience", {})
            employment = vacancy_data.get("employment", {})
            schedule = vacancy_data.get("schedule", {})
            snippet = vacancy_data.get("snippet", {})

            salary_from = salary.get("from") if salary else None
            salary_to = salary.get("to") if salary else None
            currency = salary.get("currency") if salary else None

            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO vacancies (
                        vacancy_id, employer_id, title, salary_from, salary_to, currency,
                        experience, employment, schedule, url, published_date, 
                        requirement, responsibility, area, work_format
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (vacancy_id) DO UPDATE SET
                    title = EXCLUDED.title,
                    salary_from = EXCLUDED.salary_from,
                    salary_to = EXCLUDED.salary_to,
                    currency = EXCLUDED.currency,
                    experience = EXCLUDED.experience,
                    employment = EXCLUDED.employment,
                    schedule = EXCLUDED.schedule,
                    url = EXCLUDED.url,
                    published_date = EXCLUDED.published_date,
                    requirement = EXCLUDED.requirement,
                    responsibility = EXCLUDED.responsibility,
                    area = EXCLUDED.area,
                    work_format = EXCLUDED.work_format
                """,
                    (
                        vacancy_data.get("id"),
                        employer.get("id"),
                        vacancy_data.get("name"),
                        salary_from,
                        salary_to,
                        currency,
                        experience.get("name"),
                        employment.get("name"),
                        schedule.get("name"),
                        vacancy_data.get("alternate_url"),
                        vacancy_data.get("published_at"),
                        snippet.get("requirement", ""),
                        snippet.get("responsibility", ""),
                        vacancy_data.get("area", {}).get("name", ""),
                        (
                            vacancy_data.get("work_format", [{}])[0].get("name", "")
                            if vacancy_data.get("work_format")
                            else ""
                        ),
                    ),
                )

            print(f"Вакансия '{vacancy_data.get('name')}' добавлена/обновлена")

        except Exception as e:
            print(f"Ошибка при добавлении вакансии {vacancy_data.get('name')}: {e}")

    def get_companies_and_vacancies_count(self):
        """
        Получает список всех компаний и количество вакансий у каждой компании.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT e.name, COUNT(v.vacancy_id) as vacancies_count
                    FROM employers e
                    LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                    GROUP BY e.employer_id, e.name
                    ORDER BY vacancies_count DESC
                """
                )
                return cur.fetchall()
        except Exception as e:
            print(f"Ошибка при получении списка компаний: {e}")
            return []

    def get_all_vacancies(self):
        """
        Получает список всех вакансий с указанием названия компании,
        названия вакансии, зарплаты и ссылки на вакансию.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT 
                        e.name as company_name,
                        v.title as vacancy_title,
                        v.salary_from,
                        v.salary_to,
                        v.currency,
                        v.url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.employer_id
                    ORDER BY e.name, v.title
                """
                )
                return cur.fetchall()
        except Exception as e:
            print(f"Ошибка при получении списка вакансий: {e}")
            return []

    def get_avg_salary(self):
        """
        Получает среднюю зарплату по вакансиям.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT AVG((COALESCE(salary_from, salary_to, 0) + COALESCE(salary_to, salary_from, 0)) / 2) 
                    FROM vacancies 
                    WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL
                """
                )
                result = cur.fetchone()
                return float(result[0]) if result and result[0] is not None else 0.0
        except Exception as e:
            print(f"Ошибка при расчете средней зарплаты: {e}")
            return 0.0

    def get_vacancies_with_higher_salary(self):
        """
        Получает список всех вакансий, у которых зарплата выше средней по всем вакансиям.
        """
        try:
            avg_salary = self.get_avg_salary()
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT 
                        e.name as company_name,
                        v.title as vacancy_title,
                        v.salary_from,
                        v.salary_to,
                        v.currency,
                        v.url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.employer_id
                    WHERE (COALESCE(v.salary_from, 0) + COALESCE(v.salary_to, 0)) / 2 > %s
                    ORDER BY (COALESCE(v.salary_from, 0) + COALESCE(v.salary_to, 0)) / 2 DESC
                """,
                    (avg_salary,),
                )
                return cur.fetchall()
        except Exception as e:
            print(f"Ошибка при получении вакансий с высокой зарплатой: {e}")
            return []

    def get_vacancies_with_keyword(self, keyword: str):
        """
        Получает список всех вакансий, в названии которых содержатся переданные в метод слова.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT 
                        e.name as company_name,
                        v.title as vacancy_title,
                        v.salary_from,
                        v.salary_to,
                        v.currency,
                        v.url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.employer_id
                    WHERE LOWER(v.title) LIKE LOWER(%s)
                    ORDER BY e.name, v.title
                """,
                    (f"%{keyword}%",),
                )
                return cur.fetchall()
        except Exception as e:
            print(f"Ошибка при поиске вакансий по ключевому слову '{keyword}': {e}")
            return []
