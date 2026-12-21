import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu części samochodowych (powtarzalny dzięki seed)."""
    rng = random.Random(seed)
    nazwy = [
        "Filtr oleju",
        "Klocki hamulcowe (przód)",
        "Tarcza hamulcowa",
        "Świeca zapłonowa",
        "Pasek klinowy",
        "Akumulator 12V 60Ah",
        "Płyn chłodniczy 5L",
    ]
    dane = [{"nazwa": nazwa, "liczba": rng.randint(2, 25)} for nazwa in nazwy]
    return pd.DataFrame(dane, columns=["nazwa", "liczba"])


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan towaru o n sztuk lub dodaje nowy towar, jeśli go nie ma."""
    if not nazwa or not nazwa.strip():
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Przyjmowana ilość musi być liczbą całkowitą >= 1.")

    nazwa_clean = nazwa.strip()
    nowy_df = df.copy()

    # Szukamy towaru bez uwzględniania wielkości liter
    maska = nowy_df["nazwa"].str.lower() == nazwa_clean.lower()

    if maska.any():
        # Zgodne z pandas 3.x (bez przypisań łańcuchowych)
        idx = nowy_df.index[maska][0]
        nowy_df.loc[idx, "liczba"] = int(nowy_df.loc[idx, "liczba"]) + int(n)
    else:
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_clean, "liczba": int(n)}])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru o n sztuk. Zgłasza ValueError przy braku towaru lub zbyt małej ilości."""
    if not nazwa or not nazwa.strip():
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Wydawana ilość musi być liczbą całkowitą >= 1.")

    nazwa_clean = nazwa.strip()
    nowy_df = df.copy()

    maska = nowy_df["nazwa"].str.lower() == nazwa_clean.lower()
    if not maska.any():
        raise ValueError(f"Towar '{nazwa_clean}' nie istnieje w magazynie.")

    idx = nowy_df.index[maska][0]
    aktualny_stan = int(nowy_df.loc[idx, "liczba"])

    if aktualny_stan < n:
        raise ValueError(
            f"Za mało towaru '{nowy_df.loc[idx, 'nazwa']}'. "
            f"Dostępne: {aktualny_stan} szt., próba wydania: {n} szt."
        )

    nowy_df.loc[idx, "liczba"] = aktualny_stan - int(n)
    return nowy_df


def niskie_stany(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Dodatkowa funkcja: zwraca towary wymagające uzupełnienia (stan <= prog)."""
    return df.loc[df["liczba"] <= prog].copy()
