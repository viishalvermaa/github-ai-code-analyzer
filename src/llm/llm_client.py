from google import genai
from src.config.settings import GEMINI_API_KEY

class LLMClient:
    """
    Wrapper around Gemini API
    """

    def __init__(self):
        self.client=genai.Client(api_key=GEMINI_API_KEY)

    def generate(self, prompt: str) -> str:
        """
        Send prompt to Gemini and get respnse
        """

        response=self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return response.text