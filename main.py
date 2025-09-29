from src.database import DBManager
from src.hh_api import HeadHunterAPI


def main():

    hh_api = HeadHunterAPI()
    db_manager = DBManager()

    try:
        print("1. Создание таблиц в базе данных...")
        db_manager.create_tables()
        print("Таблицы созданы успешно")

        print("\n2. Получение списка работодателей...")
        employers = hh_api.get_employers()
        print(f"Найдено уникальных работодателей: {len(employers)}")

        print("\n3. Сохранение первых 10 работодателей в базу данных...")
        successful_employers = 0
        for i, employer in enumerate(employers[:10]):
            print(f"  Обработка {i + 1}/{len(employers)}: {employer.get('name')}")

            try:
                db_manager.insert_employer(employer)
                successful_employers += 1

            except Exception as e:
                print(f"Ошибка: {e}")
                continue

        print(f"Успешно сохранено работодателей: {successful_employers}")

        print("\n4. Получение вакансий")
        all_vacancies = []

        for i, employer in enumerate(employers):
            employer_name = employer.get("name", "Неизвестно")
            employer_id = employer.get("id")

            print(f"Получение вакансий для {i + 1}/{len(employers)}: {employer_name}")

            try:
                vacancies = hh_api.get_employer_vacancies(employer_id, pages=2)
                all_vacancies.extend(vacancies)
                print(f"Найдено вакансий: {len(vacancies)}")

                for vacancy in vacancies:
                    db_manager.insert_vacancy(vacancy)

            except Exception as e:
                print(f"Ошибка при получении вакансий: {e}")

        print(f"✓ Всего получено вакансий: {len(all_vacancies)}")

        print("\n5. Анализ данных")
        print("=" * 50)

        companies_stats = db_manager.get_companies_and_vacancies_count()
        print("\nКОМПАНИИ И КОЛИЧЕСТВО ВАКАНСИЙ:")
        print("-" * 40)
        for company, count in companies_stats:
            print(f"  {company}: {count} вакансий")

        avg_salary = db_manager.get_avg_salary()
        print(f"\n💰 СРЕДНЯЯ ЗАРПЛАТА: {avg_salary:,.0f} руб.".replace(",", " "))

        all_vacancies_db = db_manager.get_all_vacancies()
        print(f"\n📋 ВСЕ ВАКАНСИИ (первые 5 из {len(all_vacancies_db)}):")
        print("-" * 40)
        for i, vacancy in enumerate(all_vacancies_db[:5]):
            company, title, salary_from, salary_to, currency, url = vacancy
            salary_info = "Не указана"
            if salary_from or salary_to:
                if salary_from and salary_to:
                    salary_info = f"{salary_from:,} - {salary_to:,} {currency}".replace(
                        ",", " "
                    )
                elif salary_from:
                    salary_info = f"от {salary_from:,} {currency}".replace(",", " ")
                elif salary_to:
                    salary_info = f"до {salary_to:,} {currency}".replace(",", " ")

            print(f"  {i + 1}. {company}")
            print(f"     Должность: {title}")
            print(f"     Зарплата: {salary_info}")
            print(f"     Ссылка: {url[:60]}...")
            print()

        high_salary_vacancies = db_manager.get_vacancies_with_higher_salary()
        print(f"\n🚀 ВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ ({len(high_salary_vacancies)}):")
        print("-" * 40)
        for i, vacancy in enumerate(high_salary_vacancies[:1]):
            company, title, salary_from, salary_to, currency, url = vacancy
            avg_salary_val = (
                (salary_from + salary_to) / 2
                if salary_from and salary_to
                else salary_from or salary_to or 0
            )
            print(f"  {i + 1}. {company}: {title}")
            print(
                f"     Зарплата: {salary_from:,} - {salary_to:,} {currency}".replace(
                    ",", " "
                )
            )
            print(f"     Средняя: {avg_salary_val:,.0f} руб.".replace(",", " "))
            print()

        print("\n🔍 ПОИСК ВАКАНСИЙ ПО КЛЮЧЕВЫМ СЛОВАМ:")
        print("-" * 40)
        keyword = input("Введите ключевое слово: ")

        keyword_vacancies = db_manager.get_vacancies_with_keyword(keyword)
        if keyword_vacancies:
            print(
                f"\n  По ключевому слову '{keyword}' найдено: {len(keyword_vacancies)} вакансий"
            )
            for i, vacancy in enumerate(keyword_vacancies[:2]):
                company, title, salary_from, salary_to, currency, url = vacancy
                salary_info = "Не указана"
                if salary_from or salary_to:
                    if salary_from and salary_to:
                        salary_info = (
                            f"{salary_from:,} - {salary_to:,} {currency}".replace(
                                ",", " "
                            )
                        )
                    elif salary_from:
                        salary_info = f"от {salary_from:,} {currency}".replace(",", " ")
                    elif salary_to:
                        salary_info = f"до {salary_to:,} {currency}".replace(",", " ")

                print(f"    {i + 1}. {company}: {title}")
                print(f"       Зарплата: {salary_info}")

    except Exception as e:
        print(f"Произошла ошибка: {e}")

    finally:
        db_manager.close_connection()
        print("\nРабота завершена!")


if __name__ == "__main__":
    main()
