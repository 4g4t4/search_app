"""
Generator zapytań SQL na podstawie pytań w języku naturalnym
"""
from typing import Optional
from ai.gemini_client import GeminiClient
from utils.sql_parser import extract_sql_from_response
from utils.pl_normalizer import enhance_sql_with_polish_variants


class SQLGenerator:
    """
    Generuje zapytania SQL na podstawie pytań użytkownika.

    Attributes:
        gemini: Klient Gemini AI
        model_name: Nazwa modelu do użycia
    """

    def __init__(self, gemini: GeminiClient, model_name: str):
        """
        Inicjalizuje generator SQL.

        Args:
            gemini: Instancja klienta Gemini
            model_name: Nazwa modelu (np. 'gemini-2.5-flash')
        """
        self.gemini = gemini
        self.model_name = model_name

    def generate(self, user_prompt: str, schema: str) -> tuple[Optional[str], Optional[str]]:
        """
        Generuje zapytanie SQL z promptu użytkownika.

        Args:
            user_prompt: Pytanie użytkownika w języku naturalnym
            schema: Schemat tabeli BigQuery

        Returns:
            Tuple (sql, error):
            - sql: Wygenerowane zapytanie SQL lub None
            - error: None jeśli sukces, komunikat błędu jeśli niepowodzenie

        Example:
            >>> generator = SQLGenerator(gemini_client, "gemini-2.5-flash")
            >>> sql, error = generator.generate("Jaka sprzedaż w Warszawie?", schema)
            >>> if not error:
            ...     print(sql)
        """
        prompt = self._build_prompt(user_prompt, schema)

        try:
            # Wygeneruj odpowiedź z AI
            response = self.gemini.generate(
                model=self.model_name,
                prompt=prompt,
                temperature=0.0
            )

            # Wyekstrahuj SQL
            sql = extract_sql_from_response(response)
            if not sql:
                return None, "Nie udało się wygenerować SQL"

            # Dodaj warianty polskich znaków
            sql = enhance_sql_with_polish_variants(sql)

            return sql, None

        except Exception as e:
            return None, f"Błąd generowania SQL: {str(e)}"

    def _build_prompt(self, user_prompt: str, schema: str) -> str:
        """
        Tworzy prompt dla modelu AI.

        Args:
            user_prompt: Pytanie użytkownika
            schema: Schemat tabeli

        Returns:
            Sformatowany prompt
        """
        return f"""Jesteś ekspertem SQL. Wygeneruj zapytanie SQL na podstawie schematu i pytania.

SCHEMAT TABELI:
{schema}

PYTANIE UŻYTKOWNIKA:
{user_prompt}

ZASADY:
1. Zwróć TYLKO kod SQL, bez wyjaśnień
2. Zapytanie MUSI zaczynać się od SELECT
3. Dla filtrów tekstowych użyj: LOWER(kolumna) LIKE '%wartość%'
4. ZAWSZE używaj aliasów AS dla funkcji agregujących (np. SUM(x) AS suma)
5. Aliasy powinny być opisowe po polsku (np. suma_sprzedaży, liczba_rekordow)
6. Jeśli pyta o ilość to policz count i zwróć wynik
7. Jeśli pyta o sumę sprzedaży wtedy użyj sum dla kolumny amount
6. Ogranicz wyniki do 100 wierszy (LIMIT 100)
"""