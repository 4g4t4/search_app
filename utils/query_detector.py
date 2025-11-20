"""
Wykrywanie typu zapytania użytkownika (dane vs rozmowa)
"""


def is_data_query(prompt: str) -> bool:
    """
    Sprawdza czy wiadomość użytkownika to rzeczywiste zapytanie o dane.
    Zwraca False dla zwykłych konwersacji (dzięki, cześć, ok, itp.)

    Args:
        prompt: Wiadomość od użytkownika

    Returns:
        True jeśli to zapytanie o dane, False jeśli zwykła rozmowa

    Example:
        >>> is_data_query("jaka sprzedaż w warszawie?")
        True
        >>> is_data_query("dzięki")
        False
    """
    prompt_lower = prompt.lower().strip()

    # Lista fraz konwersacyjnych (nie-zapytania o dane)
    conversational_phrases = [
        'dzięki', 'dziękuję', 'dziekuje', 'thx', 'thanks',
        'ok', 'okej', 'okay', 'spoko', 'super', 'git',
        'cześć', 'czesc', 'hej', 'hey', 'siema', 'witam', 'dzień dobry', 'dobry', 'elo',
        'pa', 'papa', 'do widzenia', 'nara', 'bye',
        'tak', 'nie', 'no', 'aha', 'mhm', 'uhm', 'a',
        'pomocy', 'help', 'co potrafisz', 'jak działasz'
    ]

    # Jeśli wiadomość to tylko konwersacyjna fraza
    if any(phrase == prompt_lower or prompt_lower.startswith(phrase + ' ')
           for phrase in conversational_phrases):
        return False

    # Jeśli bardzo krótka (1-2 znaki) prawdopodobnie nie jest zapytaniem
    if len(prompt_lower) <= 2:
        return False

    # W przeciwnym razie traktuj jako zapytanie o dane
    return True


def generate_conversational_response(prompt: str) -> str:
    """
    Generuje uprzejmą odpowiedź na wiadomości konwersacyjne.

    Args:
        prompt: Wiadomość od użytkownika

    Returns:
        Odpowiednia odpowiedź konwersacyjna

    Example:
        >>> generate_conversational_response("dzięki")
        'Nie ma za co! Jeśli masz więcej pytań o dane, śmiało pytaj.'
    """
    prompt_lower = prompt.lower().strip()

    # Podziękowania
    if any(word in prompt_lower for word in ['dzięki', 'dziękuję', 'dziekuje', 'thx', 'thanks']):
        return "Nie ma za co! Jeśli masz więcej pytań o dane, śmiało pytaj."

    # Powitania
    if any(word in prompt_lower for word in ['cześć', 'czesc', 'hej', 'hey', 'siema', 'witam', 'dzień dobry', 'elo']):
        return "Cześć! Zadaj mi pytanie o dane z bazy, a pomogę Ci je znaleźć."

    # Pożegnania
    if any(word in prompt_lower for word in ['pa', 'papa', 'do widzenia', 'nara', 'bye']):
        return "Do zobaczenia! Wracaj, gdy będziesz potrzebować danych."

    # Pytania o możliwości
    if any(word in prompt_lower for word in ['pomocy', 'help', 'co potrafisz', 'jak działasz']):
        return "Pomogę Ci znaleźć dane z bazy. Zadaj pytanie w stylu: 'Ile kabli w Warszawie?', 'Pokaż wszystkie miasta w Małopolsce', 'Suma kabli w województwie mazowieckim'."

    # Domyślna odpowiedź dla innych krótkich wiadomości
    return "Rozumiem. Jeśli chcesz zapytać o dane, po prostu napisz pytanie."