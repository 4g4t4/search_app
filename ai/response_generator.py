"""
Generator odpowiedzi AI na podstawie wyników z bazy danych
"""
from typing import Union, Dict, List, Optional
from ai.gemini_client import GeminiClient


class ResponseGenerator:
    """
    Generuje odpowiedzi AI na podstawie danych z BigQuery.

    Attributes:
        gemini: Klient Gemini AI
        model_name: Nazwa modelu do użycia
    """

    def __init__(self, gemini: GeminiClient, model_name: str):
        """
        Inicjalizuje generator odpowiedzi.

        Args:
            gemini: Instancja klienta Gemini
            model_name: Nazwa modelu (np. 'gemini-2.5-flash')
        """
        self.gemini = gemini
        self.model_name = model_name

    def generate(
            self,
            user_prompt: str,
            result: Union[Dict, List],
            sql_query: str
    ) -> tuple[Optional[str], Optional[str]]:
        """
        Generuje odpowiedź AI na podstawie wyniku z bazy.

        Args:
            user_prompt: Oryginalne pytanie użytkownika
            result: Wynik z BigQuery (dict lub list)
            sql_query: Wykonane zapytanie SQL

        Returns:
            Tuple (answer, error):
            - answer: Wygenerowana odpowiedź lub None
            - error: None jeśli sukces, komunikat błędu jeśli niepowodzenie

        Example:
            >>> generator = ResponseGenerator(gemini_client, "gemini-2.5-flash")
            >>> answer, error = generator.generate(
            ...     "Ile kabli?",
            ...     {"suma": 5000},
            ...     "SELECT SUM(x) AS suma FROM table"
            ... )
            >>> if not error:
            ...     print(answer)
        """
        try:
            # Formatuj wynik
            if isinstance(result, dict):
                result_text = "\n".join([f"{k}: {v}" for k, v in result.items()])
            else:
                result_text = str(result)

            # Zbuduj prompt
            prompt = self._build_prompt(user_prompt, result_text, sql_query)

            # Wygeneruj odpowiedź
            answer = self.gemini.generate(
                model=self.model_name,
                prompt=prompt,
                temperature=0.3
            )

            return answer, None

        except Exception as e:
            return None, f"Błąd generowania odpowiedzi: {str(e)}"

    def _build_prompt(self, user_prompt: str, result_text: str, sql_query: str) -> str:
        """
        Tworzy prompt dla modelu AI.

        Args:
            user_prompt: Pytanie użytkownika
            result_text: Sformatowany wynik z bazy
            sql_query: Wykonane zapytanie SQL

        Returns:
            Sformatowany prompt
        """
        return f"""Odpowiedz na pytanie na podstawie danych z bazy.

PYTANIE:
{user_prompt}

WYKONANE SQL:
{sql_query}

WYNIK:
{result_text}

ZASADY:
1. Dane w WYNIK to odpowiedź na PYTANIE
2. SQL już zawiera wszystkie filtry
3. Podaj konkretną odpowiedź z wartościami
4. Nazwy kolumn mogą być techniczne - zinterpretuj z kontekstu
5. NIE mów że brak danych, jeśli liczby są w wyniku
"""