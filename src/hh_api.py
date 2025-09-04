import requests


class HeadHunterAPI:
    """Класс для работы с API HeadHunter"""

    def __init__(self):
        self.__url = "https://api.hh.ru/employers"
        self.__headers = {"User-Agent": "HH-User-Agent"}
        self.__params = {
            "text": "Название компании",
            "area": 1,
            "only_with_vacancies": True,
            "page": 0,
            "per_page": 100
        }
        self.__vacancies = []

    def get_vacancies(self, pages: int = 10):
        """
        Загрузка вакансии по ключевому слову с указанием количества страниц поиска.
        :param pages: Количество страниц в поиске, по умолчанию 10
        """
        for page in range(pages):
            self.__params["page"] = page
            response = self._connection()
            employers = response.json().get("items", [])
            self.__vacancies.extend(employers)
        return self.__vacancies

    def _connection(self):
        """Подключение к API hh.ru"""
        response = requests.get(self.__url, headers=self.__headers, params=self.__params)
        if response.status_code != 200:
            raise ConnectionError("Не удалось подключиться к HH.ru API")
        return response
