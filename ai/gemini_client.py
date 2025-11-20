"""
Klient do komunikacji z Google Gemini AI
"""
from google import genai


class GeminiClient:
    """
    Klient do interakcji z Google Gemini AI.

    Attributes:
        client: Klient genai
        project_id: ID projektu Google Cloud
        location: Region Google Cloud
    """

    def __init__(self, project_id: str, location: str):
        """
        Inicjalizuje klienta Gemini.

        Args:
            project_id: ID projektu Google Cloud
            location: Region (np. 'us-central1')
        """
        self.project_id = project_id
        self.location = location
        self.client = genai.Client(
            vertexai=True,
            project=project_id,
            location=location
        )

    def generate(self, model: str, prompt: str, temperature: float = 0.0) -> str:
        """
        Generuje odpowiedź z modelu AI.

        Args:
            model: Nazwa modelu (np. 'gemini-2.5-flash')
            prompt: Prompt dla modelu
            temperature: Temperatura generowania (0.0 = deterministyczne)

        Returns:
            Wygenerowana odpowiedź

        Raises:
            Exception: Gdy nie uda się wygenerować odpowiedzi

        Example:
            >>> client = GeminiClient("my-project", "us-central1")
            >>> response = client.generate("gemini-2.5-flash", "Hello!")
            >>> print(response)
        """
        response = self.client.models.generate_content(
            model=model,
            contents=prompt,
            config={"temperature": temperature}
        )
        return response.text.strip()