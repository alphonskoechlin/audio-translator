"""Audio processing utilities using ffmpeg."""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional


class AudioProcessor:
    """Handle audio file conversion and processing."""

    def __init__(self, temp_dir: str, sample_rate: int = 16000, output_format: str = "wav"):
        """Initialize audio processor.
        
        Args:
            temp_dir: Directory for temporary files
            sample_rate: Target sample rate in Hz
            output_format: Output audio format (wav, mp3, etc.)
        """
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.sample_rate = sample_rate
        self.output_format = output_format
    
    def convert(self, input_path: str, output_path: Optional[str] = None) -> str:
        """Convert audio file to target format.
        
        Args:
            input_path: Path to input audio file
            output_path: Optional output path. If None, creates temp file.
        
        Returns:
            Path to converted audio file
        
        Raises:
            FileNotFoundError: If input file doesn't exist
            RuntimeError: If ffmpeg conversion fails
        """
        input_path = Path(input_path)
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        # Generate output path if not provided
        if output_path is None:
            temp_file = tempfile.NamedTemporaryFile(
                suffix=f".{self.output_format}",
                dir=self.temp_dir,
                delete=False
            )
            output_path = temp_file.name
            temp_file.close()
        
        output_path = Path(output_path)
        
        # Build ffmpeg command
        cmd = [
            "ffmpeg",
            "-i", str(input_path),
            "-ar", str(self.sample_rate),  # Sample rate
            "-ac", "1",  # Mono
            "-y",  # Overwrite output
            str(output_path)
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            return str(output_path)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"ffmpeg conversion failed: {e.stderr}")
        except FileNotFoundError:
            raise RuntimeError(
                "ffmpeg not found. Install with: brew install ffmpeg"
            )
    
    def get_duration(self, audio_path: str) -> float:
        """Get audio file duration in seconds.
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Duration in seconds
        """
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path)
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            return float(result.stdout.strip())
        except (subprocess.CalledProcessError, ValueError):
            return 0.0
    
    def cleanup(self, file_path: str):
        """Remove temporary file.
        
        Args:
            file_path: Path to file to remove
        """
        try:
            Path(file_path).unlink(missing_ok=True)
        except Exception:
            pass  # Best effort cleanup
