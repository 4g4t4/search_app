"""
Narzędzia do normalizacji polskich znaków w zapytaniach SQL
"""
import re
from typing import List


def remove_polish_suffixes(text: str) -> str:
    """
    Usuwa polskie końcówki deklinacyjne z tekstu.

    Args:
        text: Tekst do przetworzenia

    Returns:
        Tekst bez końcówek (rdzeń słowa)

    Example:
        >>> remove_polish_suffixes("małopolskie")
        'małopolsk'
    """
    SUFFIXES = [
        'skimi', 'skich', 'skie', 'ską', 'ski', 'ska',
        'ckich', 'ckie', 'cką', 'cki', 'cka',
        'iego', 'iej', 'imi', 'ie', 'ą', 'a', 'i', 'y', 'e', 'o', 'u'
    ]

    text_lower = text.lower()

    for suffix in SUFFIXES:
        if text_lower.endswith(suffix) and len(text_lower) > len(suffix) + 2:
            return text_lower[:-len(suffix)]

    return text_lower


def expand_polish_variants(text: str) -> List[str]:
    """
    Generuje warianty z polskimi znakami.
    Jeśli tekst zawiera polskie znaki, zwraca tylko oryginalny.
    Jeśli nie zawiera, generuje warianty z polskimi znakami.

    Args:
        text: Tekst do rozszerzenia

    Returns:
        Lista wariantów (max 8)

    Example:
        >>> expand_polish_variants("lodz")
        ['lodz', 'łodz', 'łódz']
        >>> expand_polish_variants("łódź")
        ['łódź']
    """
    PL_EXPANSIONS = {
        'a': ['a', 'ą'], 'c': ['c', 'ć'], 'e': ['e', 'ę'], 'l': ['l', 'ł'],
        'n': ['n', 'ń'], 'o': ['o', 'ó'], 's': ['s', 'ś'], 'z': ['z', 'ź', 'ż']
    }

    text_lower = text.lower()

    # Jeśli tekst już ma polskie znaki, zwróć tylko ten tekst
    has_polish = any(c in 'ąćęłńóśźż' for c in text_lower)
    if has_polish:
        return [text_lower]

    # Sprawdź czy w ogóle są znaki do rozszerzenia
    has_expandable = any(c in PL_EXPANSIONS for c in text_lower)
    if not has_expandable:
        return [text_lower]

    # Generuj warianty (tylko polskie znaki)
    variants = ['']
    for char in text_lower:
        if char in PL_EXPANSIONS:
            new_variants = []
            for variant in variants:
                for pl_char in PL_EXPANSIONS[char]:
                    if pl_char != char:  # Tylko polskie znaki
                        new_variants.append(variant + pl_char)
            variants = new_variants if new_variants else [v + char for v in variants]
        else:
            variants = [v + char for v in variants]

    # ZAWSZE dodaj oryginalny tekst na początku
    all_variants = [text_lower] + list(set(variants))

    # Ogranicz do max 8 wariantów
    return all_variants[:8]


def enhance_sql_with_polish_variants(sql_query: str) -> str:
    """
    Rozszerza warunki LIKE w SQL o warianty z polskimi znakami.

    Args:
        sql_query: Zapytanie SQL

    Returns:
        SQL z rozszerzonymi warunkami LIKE

    Example:
        WHERE LOWER(x) LIKE '%malopol%'
        ->
        WHERE (LOWER(x) LIKE '%malopol%' OR LOWER(x) LIKE '%małopol%')
    """
    pattern = r"(LOWER\([^)]+\)\s+LIKE\s+'%([^'%]+)%')"

    def replace_with_variants(match):
        search_value = match.group(2)
        column_part = match.group(1).split(' LIKE')[0]

        # KROK 1: Usuń końcówki deklinacyjne
        stemmed = remove_polish_suffixes(search_value)

        # KROK 2: Generuj warianty z polskimi znakami
        variants = expand_polish_variants(stemmed)

        # Jeśli tylko jeden wariant, zwróć prosty warunek
        if len(variants) == 1:
            return f"{column_part} LIKE '%{variants[0]}%'"

        # Utwórz warunki OR dla wszystkich wariantów
        conditions = [f"{column_part} LIKE '%{v}%'" for v in variants]
        return f"({' OR '.join(conditions)})"

    return re.sub(pattern, replace_with_variants, sql_query, flags=re.IGNORECASE)