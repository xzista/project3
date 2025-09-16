import requests

from src.settings import DEFAULT_COMPANIES


class HeadHunterAPI:
    """Класс для работы с API HeadHunter"""

    def __init__(self):
        self.__url = "https://api.hh.ru/"
        self.__headers = {"User-Agent": "HH-User-Agent (vacancy-analyser/1.0)"}
        self.__employers = []
        self.__vacancies = []

    def get_employers(self, companies: list=DEFAULT_COMPANIES, pages: int = 10):
        """
        Загрузка вакансии с указанием количества страниц поиска.
        :param pages: Количество страниц в поиске, по умолчанию 10
        :param companies: Список компаний для поиска вакансий
        """
        params = {
            "text": "",
            "only_with_vacancies": True,
            "page": 0,
            "per_page": 100
        }

        for company in companies:
            params["text"] = company
            for page in range(pages):
                params["page"] = page

                response = self._connection(f'{self.__url}employers', params)
                employers = response.json().get("items", [])
                result_employers = []
                for employer in employers:
                    result_employers.append({employer['name']: employer})
                self.__employers.extend(result_employers)
        return self.__employers

    def get_employer_vacancies(self, employer_id: str, pages: int=10):
        """Получение вакансий конкретного работодателя"""

        params = {
        "employer_id": employer_id,
        "per_page": 100,
        "page": 0
        }

        for page in range(pages):
            params["page"] = page

            response = self._connection(f'{self.__url}vacancies', params)
            vacancies = response.json().get("items", [])
            self.__vacancies.extend(vacancies)
        return self.__vacancies


    def _connection(self, url, params):
        """Подключение к API hh.ru"""
        response = requests.get(url=url, headers=self.__headers, params=params)
        if response.status_code != 200:
            raise ConnectionError("Не удалось подключиться к HH.ru API")
        return response


# if __name__ == '__main__':
#     hh_api = HeadHunterAPI()
#     response = hh_api.get_employers()
#     print(response)
#     print(len(response))
