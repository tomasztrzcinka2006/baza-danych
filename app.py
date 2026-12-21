import streamlit as st
from magazyn import generuj_towary, niskie_stany, przyjecie, wydanie

st.set_page_config(page_title="Magazyn - Etap 1", page_icon="📦")
st.title("📦 System obsługi magazynu (Etap 1)")
st.caption("Dane przechowywane wyłącznie w pamięci sesji (bez bazy danych i plików).")

# Inicjalizacja danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych
with st.form("formularz_magazynowy", clear_on_submit=False):
    st.subheader("Rejestracja ruchu magazynowego")
    nazwa_towaru = st.text_input("Towar", placeholder="np. Filtr oleju")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio(
        "Rodzaj operacji",
        options=["Przyjęcie", "Wydanie"],
        horizontal=True,
    )
    zatwierdzono = st.form_submit_button("Zatwierdź operację")

if zatwierdzono:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Przyjęto: {nazwa_towaru.strip()} (+{int(ilosc)} szt.).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Wydano: {nazwa_towaru.strip()} (-{int(ilosc)} szt.).")
    except ValueError as blad:
        st.error(str(blad))

# Tabela aktualnego stanu magazynu
st.subheader("Aktualny stan magazynu")
st.dataframe(
    st.session_state["towary"],
    use_container_width=True,
    hide_index=True,
    column_config={
        "nazwa": "Nazwa towaru",
        "liczba": "Stan (szt.)",
    },
)

# Dodatkowa funkcja: alert niskich stanów
st.subheader("Alert niskich stanów (≤ 5 szt.)")
do_zamowienia = niskie_stany(st.session_state["towary"], prog=5)
if do_zamowienia.empty:
    st.info("Wszystkie towary mają bezpieczny zapas.")
else:
    st.warning("Poniższe towary wymagają uzupełnienia:")
    st.dataframe(do_zamowienia, use_container_width=True, hide_index=True)
st.divider()
st.subheader("Analiza i podsumowanie magazynu")

df_podsumowanie = st.session_state["towary"]

# 1. Karty z kluczowymi wskaźnikami (KPI)
k1, k2, k3 = st.columns(3)
k1.metric("Liczba pozycji (SKU)", len(df_podsumowanie))
k2.metric("Łącznie sztuk", int(df_podsumowanie["liczba"].sum()))
k3.metric("Średnio na pozycję", round(float(df_podsumowanie["liczba"].mean()), 1))

# 2. Wykres słupkowy stanów magazynowych
st.bar_chart(df_podsumowanie.set_index("nazwa")["liczba"])

# 3. Wyszukiwarka towarów
szukaj = st.text_input("Szukaj towaru po nazwie", placeholder="np. filtr, olej...")
if szukaj.strip():
    wynik = df_podsumowanie[
        df_podsumowanie["nazwa"].str.contains(szukaj.strip(), case=False, na=False)
    ]
    st.dataframe(
        wynik,
        use_container_width=True,
        hide_index=True,
        column_config={"nazwa": "Nazwa towaru", "liczba": "Stan (szt.)"},
    )
