"""
Klient do komunikacji z Google BigQuery
"""
from google.cloud import bigquery
from google.cloud.bigquery import Table
from typing import Union, Optional, Dict, List


class BigQueryClient:
    """
    Klient do wykonywania zapytań w Google BigQuery.

    Attributes:
        client: Klient BigQuery
        project_id: ID projektu Google Cloud
    """

    def __init__(self, project_id: str):
        """
        Inicjalizuje klienta BigQuery.

        Args:
            project_id: ID projektu Google Cloud
        """
        self.project_id = project_id
        self.client = bigquery.Client(project=project_id)

    def execute_query(self, sql_query: str) -> tuple[Union[Dict, List, None], Optional[str]]:
        """
        Wykonuje zapytanie SQL i zwraca wyniki.

        Args:
            sql_query: Zapytanie SQL do wykonania

        Returns:
            Tuple (wynik, error):
            - wynik: Dict dla pojedynczego wiersza, List dla wielu, None przy błędzie
            - error: None jeśli sukces, komunikat błędu jeśli niepowodzenie

        Example:
            >>> client = BigQueryClient("my-project")
            >>> result, error = client.execute_query("SELECT * FROM table LIMIT 1")
            >>> if not error:
            ...     print(result)
        """
        try:
            query_job = self.client.query(sql_query)
            df = query_job.result().to_dataframe()

            # Brak wyników
            if df.empty:
                return None, "Brak wyników"

            # Wszystkie wartości to NULL (np. SUM bez dopasowań)
            if len(df) == 1 and df.iloc[0].isna().all():
                return None, "Nie znaleziono pasujących danych"

            # Pojedynczy wiersz - zwróć jako dict
            if len(df) == 1:
                return df.iloc[0].to_dict(), None

            # Wiele wierszy - zwróć jako listę dict
            return df.to_dict('records'), None

        except Exception as e:
            return None, f"Błąd BigQuery: {str(e)}"

    def get_table_schema(self, table_ref: str) -> str:
        """
        Pobiera schemat tabeli z BigQuery.

        Args:
            table_ref: Pełna nazwa tabeli (project.dataset.table)

        Returns:
            String ze schematem tabeli lub komunikat błędu

        Example:
            >>> client = BigQueryClient("my-project")
            >>> schema = client.get_table_schema("my-project.dataset.table")
            >>> print(schema)
        """
        try:
            table: Table = self.client.get_table(table_ref)
            cols = "\n".join([f"- {f.name}: {f.field_type}" for f in table.schema])
            return f"Tabela: `{table_ref}`\n\nKolumny:\n{cols}"
        except Exception as e:
            return f"Błąd pobierania schematu: {e}"