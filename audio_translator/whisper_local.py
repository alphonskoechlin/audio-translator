"""Local Whisper CLI wrapper."""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional


class LocalWhisperClient:
    """Client for local Whisper CLI."""

    def __init__(self, model: str = "small", whisper_bin: str = "whisper"):
        """Initialize local Whisper client.
        
        Args:
            model: Whisper model name (tiny, base, small, medium, large, turbo)
            whisper_bin: Path to whisper binary (default: "whisper")
        """
        self.model = model
        self.whisper_bin = whisper_bin
    
    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        task: str = "transcribe"
    ) -> str:
        """Transcribe audio file to text using local Whisper.
        
        Args:
            audio_path: Path to audio file
            language: Optional language code (e.g., "en", "de", "fr")
            task: "transcribe" or "translate" (translate = X->English)
        
        Returns:
            Transcribed text
        
        Raises:
            RuntimeError: If Whisper CLI fails
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        # Create temp output directory
        with tempfile.TemporaryDirectory() as temp_dir:
            cmd = [
                self.whisper_bin,
                str(audio_path),
                "--model", self.model,
                "--output_dir", temp_dir,
                "--output_format", "txt",
                "--task", task
            ]
            
            if language:
                cmd.extend(["--language", language])
            
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    check=True
                )
                
                # Read output file
                output_file = Path(temp_dir) / f"{audio_path.stem}.txt"
                if output_file.exists():
                    return output_file.read_text().strip()
                else:
                    raise RuntimeError("Whisper output file not found")
            
            except subprocess.CalledProcessError as e:
                raise RuntimeError(f"Whisper transcription failed: {e.stderr}")
            except FileNotFoundError:
                raise RuntimeError(
                    f"Whisper CLI not found at: {self.whisper_bin}. "
                    "Install with: pip install openai-whisper"
                )
    
    def translate_to_english(
        self,
        audio_path: str,
        source_language: Optional[str] = None
    ) -> str:
        """Translate audio to English using Whisper's translate task.
        
        Args:
            audio_path: Path to audio file
            source_language: Optional source language hint
        
        Returns:
            Translated text (in English)
        """
        return self.transcribe(audio_path, language=source_language, task="translate")
    
    def health_check(self) -> bool:
        """Check if Whisper CLI is accessible.
        
        Returns:
            True if CLI is available, False otherwise
        """
        try:
            result = subprocess.run(
                [self.whisper_bin, "--help"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False
