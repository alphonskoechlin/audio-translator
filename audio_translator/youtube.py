"""YouTube download utilities using yt-dlp."""

import re
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Tuple


class YouTubeDownloader:
    """Handle YouTube video downloads using yt-dlp."""

    def __init__(self, temp_dir: str = None):
        """Initialize YouTube downloader.
        
        Args:
            temp_dir: Directory for temporary files. If None, uses system temp.
        """
        if temp_dir:
            self.temp_dir = Path(temp_dir)
            self.temp_dir.mkdir(parents=True, exist_ok=True)
        else:
            self.temp_dir = Path(tempfile.gettempdir())
    
    @staticmethod
    def normalize_url(input_str: str) -> str:
        """Convert YouTube ID or URL to standard URL format.
        
        Args:
            input_str: YouTube URL or video ID
        
        Returns:
            Standard YouTube URL
        
        Raises:
            ValueError: If input is not a valid YouTube URL or ID
        """
        # Check if it's a URL
        if input_str.startswith("http"):
            # Extract video ID from URL
            match = re.search(r"(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})", input_str)
            if match:
                video_id = match.group(1)
            else:
                raise ValueError(f"Cannot extract video ID from URL: {input_str}")
        else:
            # Assume it's a video ID
            video_id = input_str
        
        # Validate video ID format (11 alphanumeric characters + underscore and hyphen)
        if not re.match(r"^[a-zA-Z0-9_-]{11}$", video_id):
            raise ValueError(f"Invalid YouTube video ID: {video_id}")
        
        return f"https://www.youtube.com/watch?v={video_id}"
    
    def download(
        self,
        url_or_id: str,
        audio_only: bool = True,
        output_path: Optional[str] = None
    ) -> str:
        """Download YouTube video or audio.
        
        Args:
            url_or_id: YouTube URL or video ID
            audio_only: If True, download audio only (MP3); if False, download full video
            output_path: Optional output path. If None, creates temp file.
        
        Returns:
            Path to downloaded file
        
        Raises:
            ValueError: If URL/ID is invalid
            RuntimeError: If yt-dlp download fails
        """
        # Normalize URL
        url = self.normalize_url(url_or_id)
        
        # Generate output path if not provided
        if output_path is None:
            suffix = ".mp3" if audio_only else ".mp4"
            temp_file = tempfile.NamedTemporaryFile(
                suffix=suffix,
                dir=self.temp_dir,
                delete=False
            )
            output_path = temp_file.name
            temp_file.close()
        
        output_path = Path(output_path)
        
        # Build yt-dlp command
        if audio_only:
            # Download audio only as MP3
            cmd = [
                "yt-dlp",
                "-x",  # Extract audio
                "--audio-format", "mp3",
                "--audio-quality", "0",  # Highest quality
                "-o", str(output_path),
                url
            ]
        else:
            # Download full video as MP4
            cmd = [
                "yt-dlp",
                "-f", "best",  # Best quality
                "-o", str(output_path),
                url
            ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            # Verify file exists and has content
            if not output_path.exists() or output_path.stat().st_size == 0:
                raise RuntimeError(f"Downloaded file is empty or missing: {output_path}")
            
            return str(output_path)
        
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"yt-dlp download failed: {e.stderr}")
        except FileNotFoundError:
            raise RuntimeError(
                "yt-dlp not found. Install with: pip install yt-dlp"
            )
    
    def get_video_info(self, url_or_id: str) -> dict:
        """Get video metadata without downloading.
        
        Args:
            url_or_id: YouTube URL or video ID
        
        Returns:
            Dictionary with video info (title, duration, etc.)
        
        Raises:
            ValueError: If URL/ID is invalid
            RuntimeError: If yt-dlp query fails
        """
        url = self.normalize_url(url_or_id)
        
        cmd = [
            "yt-dlp",
            "-J",  # JSON output
            "--no-warnings",
            url
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            import json
            info = json.loads(result.stdout)
            
            return {
                "title": info.get("title", "Unknown"),
                "duration": info.get("duration", 0),
                "uploader": info.get("uploader", "Unknown"),
                "upload_date": info.get("upload_date", "Unknown"),
                "video_id": info.get("id", "Unknown"),
            }
        
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"yt-dlp query failed: {e.stderr}")
        except Exception as e:
            raise RuntimeError(f"Failed to parse video info: {e}")
