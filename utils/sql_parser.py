"""
Narzędzia do parsowania i ekstrakcji SQL z odpowiedzi AI
"""
import re
from typing import Optional


def extract_sql_from_response(response_text: str) -> Optional[str]:
    """
    Ekstraktuje zapytanie SQL z odpowiedzi modelu AI.
    Obsługuje różne formaty: markdown code blocks, czysty SQL, itp.

    Args:
        response_text: Odpowiedź z modelu AI

    Returns:
        Wyekstrahowane zapytanie SQL lub None

    Example:
        >>> extract_sql_from_response("```sql\\nSELECT * FROM table\\n```")
        'SELECT * FROM table'
    """
    # Usuń markdown code blocks
    sql_pattern = r"```(?:sql)?\s*(SELECT.*?)```"
    match = re.search(sql_pattern, response_text, re.DOTALL | re.IGNORECASE)

    if match:
        return match.group(1).strip()

    # Jeśli nie ma markdown, szukaj SELECT
    select_pattern = r"(SELECT\s+.*?)(?:\n\n|$)"
    match = re.search(select_pattern, response_text, re.DOTALL | re.IGNORECASE)

    if match:
        return match.group(1).strip()

    # Ostatnia szansa - jeśli cały tekst zaczyna się od SELECT
    if response_text.strip().upper().startswith('SELECT'):
        return response_text.strip()

    return None