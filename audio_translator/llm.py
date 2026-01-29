"""LM-Studio API client for transcription and translation."""

import requests
from pathlib import Path
from typing import Optional


class LMStudioClient:
    """Client for LM-Studio local API."""

    def __init__(self, base_url: str, model: str = "whisper-1", timeout: int = 300):
        """Initialize LM-Studio client.
        
        Args:
            base_url: LM-Studio API base URL (e.g., http://localhost:1234/v1)
            model: Model name to use
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
    
    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        prompt: Optional[str] = None
    ) -> str:
        """Transcribe audio file to text.
        
        Args:
            audio_path: Path to audio file
            language: Optional language hint (e.g., "en", "de")
            prompt: Optional prompt to guide transcription
        
        Returns:
            Transcribed text
        
        Raises:
            RuntimeError: If API request fails
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        url = f"{self.base_url}/audio/transcriptions"
        
        with open(audio_path, "rb") as f:
            files = {"file": (audio_path.name, f, "audio/wav")}
            data = {"model": self.model}
            
            if language:
                data["language"] = language
            if prompt:
                data["prompt"] = prompt
            
            try:
                response = requests.post(
                    url,
                    files=files,
                    data=data,
                    timeout=self.timeout
                )
                response.raise_for_status()
                result = response.json()
                return result.get("text", "")
            except requests.exceptions.RequestException as e:
                raise RuntimeError(f"LM-Studio API request failed: {e}")
    
    def translate(
        self,
        text: str,
        target_language: str,
        source_language: Optional[str] = None
    ) -> str:
        """Translate text to target language using chat completion.
        
        Args:
            text: Text to translate
            target_language: Target language (e.g., "German", "English")
            source_language: Optional source language hint
        
        Returns:
            Translated text
        
        Raises:
            RuntimeError: If API request fails
        """
        url = f"{self.base_url}/chat/completions"
        
        # Build translation prompt
        if source_language:
            system_prompt = (
                f"You are a professional translator. Translate the following text "
                f"from {source_language} to {target_language}. "
                f"Provide ONLY the translation, no explanations."
            )
        else:
            system_prompt = (
                f"You are a professional translator. Translate the following text "
                f"to {target_language}. "
                f"Provide ONLY the translation, no explanations."
            )
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            "temperature": 0.3,
            "max_tokens": 4096
        }
        
        try:
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"].strip()
            else:
                raise RuntimeError("No translation result in API response")
        
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"LM-Studio translation API failed: {e}")
    
    def health_check(self) -> bool:
        """Check if LM-Studio API is accessible.
        
        Returns:
            True if API is healthy, False otherwise
        """
        try:
            url = f"{self.base_url}/models"
            response = requests.get(url, timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
