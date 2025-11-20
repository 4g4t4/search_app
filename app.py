"""
Search App - Aplikacja do wyszukiwania danych przy użyciu AI
"""
import streamlit as st
from config import GCP_PROJECT_ID, REGION, BQ_TABLE_REF, MODEL_NAME
from database.bigquery_client import BigQueryClient
from ai.gemini_client import GeminiClient
from ai.sql_generator import SQLGenerator
from ai.response_generator import ResponseGenerator
from utils.query_detector import is_data_query, generate_conversational_response


# -----------------------------------------
# INICJALIZACJA
# -----------------------------------------
@st.cache_resource
def init_app():
    """
    Inicjalizuje wszystkie komponenty aplikacji.
    Cache zapewnia, że połączenia są tworzone tylko raz.

    Returns:
        Tuple (bq_client, sql_generator, response_generator)
    """
    # Klient
    bq = BigQueryClient(GCP_PROJECT_ID)
    gemini = GeminiClient(GCP_PROJECT_ID, REGION)

    # Generatory
    sql_gen = SQLGenerator(gemini, MODEL_NAME)
    resp_gen = ResponseGenerator(gemini, MODEL_NAME)

    return bq, sql_gen, resp_gen


# Inicjalizuj komponenty
bq_client, sql_generator, response_generator = init_app()

# -----------------------------------------
# KONFIGURACJA STRONY
# -----------------------------------------
st.set_page_config(
    page_title="Search App",
    page_icon="🔍",
    layout="centered"
)

st.title("Search App")

# -----------------------------------------
# INICJALIZACJA HISTORII
# -----------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------------------
# WYŚWIETLANIE HISTORII
# -----------------------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------------------------
# GŁÓWNA LOGIKA
# -----------------------------------------
if prompt := st.chat_input("Zadaj pytanie o dane..."):
    # Dodaj pytanie użytkownika do historii
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    # Generuj odpowiedź
    with st.chat_message("assistant"):
        with st.spinner("Myślę..."):

            # Sprawdź typ zapytania
            if not is_data_query(prompt):
                # Zwykła rozmowa (dzięki, cześć, itp.)
                response = generate_conversational_response(prompt)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})

            else:
                # Zapytanie o dane - pełny pipeline

                # 1. Pobierz schemat tabeli
                schema = bq_client.get_table_schema(BQ_TABLE_REF)

                # 2. Wygeneruj SQL
                sql, error = sql_generator.generate(prompt, schema)

                if error:
                    response = f"Błąd: {error}"
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})

                else:
                    # Pokaż wygenerowany SQL
                    with st.expander("Wygenerowane SQL", expanded=False):
                        st.code(sql, language="sql")

                    # 3. Wykonaj zapytanie w BigQuery
                    result, error = bq_client.execute_query(sql)

                    if error:
                        response = f"Błąd: {error}"
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})

                    else:
                        # 4. Wygeneruj odpowiedź AI
                        answer, error = response_generator.generate(prompt, result, sql)

                        if error:
                            response = f"Błąd: {error}"
                            st.markdown(response)
                        else:
                            response = answer
                            st.markdown(response)

                            # Pokaż surowe dane
                            with st.expander("Dane z bazy", expanded=False):
                                if isinstance(result, list):
                                    st.dataframe(result, use_container_width=True)
                                else:
                                    st.json(result)

                        st.session_state.messages.append({"role": "assistant", "content": response})