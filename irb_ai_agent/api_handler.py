"""
Shared Groq API configuration for all evaluators.
This module provides a centralized way to manage Groq API credentials.
"""

import os
from groq import Groq

from dotenv import load_dotenv

load_dotenv()  # loads variables from .env

# GROQ API KEY - Set once for all evaluators
API_KEY = os.getenv("GROQ_API_KEY")

class APIHandler:
    """
    Handler class for Groq API interactions.

    Attributes:
        model (str): The Groq model to use for completions
        temperature (float): Temperature setting for API calls (0.0-1.0)
        max_tokens (int): Maximum tokens for API responses
    """

    def __init__(self,
                 provider: str = "groq",
                 model: str = "llama-3.3-70b-versatile",
                 temperature: float = 0.2,
                 max_tokens: int = 4000):
        """
        Initialize the API handler.

        Args:
            provider: API provider (currently only "groq")
            model: Model name to use for completions
            temperature: Temperature for API calls (0.0-1.0)
            max_tokens: Maximum tokens for responses
        """
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = None  # Lazy initialization

    def _get_client(self) -> Groq:
        """
        Get or create the Groq client.

        Returns:
            Groq: Configured Groq client instance
        """
        if self._client is None:
            api_key = os.environ.get("GROQ_API_KEY")
            if not api_key:
                raise ValueError("Please set GROQ_API_KEY environment variable")
            self._client = Groq(api_key=api_key)

        return self._client

    def chat_completion(self, prompt: str, system_prompt: str = None) -> str:
        """
        Create a chat completion using the Groq API.

        Args:
            prompt: The prompt/message to send to the model
            system_prompt: Optional system instructions

        Returns:
            str: The response text from the model
        """
        try:
            client = self._get_client()

            messages = []

            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })

            messages.append({
                "role": "user",
                "content": prompt
            })

            chat_completion = client.chat.completions.create(
                messages=messages,
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            return chat_completion.choices[0].message.content

        except Exception as e:
            raise Exception(f"Groq API call failed: {str(e)}")