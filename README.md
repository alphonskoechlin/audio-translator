# Audio Translator

CLI tool for macOS to transcribe and translate audio files **and YouTube videos** using local Whisper and LM-Studio.

## Features

- 🎙️ Audio transcription via local Whisper or LM-Studio
- 🎥 **YouTube support** - download videos/audio by URL or video ID
- 🌍 Translation to any language via LLM
- 🔧 Automatic audio format conversion (ffmpeg)
- ⚙️ Configurable LM-Studio API endpoint
- 📝 Output to text file or stdout
- 🚀 Integrated local Whisper Service for fast processing

## Requirements

- Python 3.8+
- ffmpeg (`brew install ffmpeg`)
- yt-dlp (`pip install yt-dlp`) - for YouTube downloads
- **Option 1 (Recommended):** Local Whisper CLI (`pip install openai-whisper`) or Whisper Service
- **Option 2:** LM-Studio running with Whisper model loaded

## Installation

```bash
# Clone and install
cd ~/code/audio-translator
pip install -e .

# Or use directly
python -m audio_translator.cli --help
```

## Configuration

Create `config.yaml`:

```yaml
lm_studio:
  base_url: "http://localhost:1234/v1"
  model: "whisper-1"  # or your loaded model
  timeout: 300

audio:
  temp_dir: "/tmp/audio-translator"
  sample_rate: 16000
  format: "wav"
```

## Usage

### Transcribe audio file (local)

```bash
# Using local Whisper (default, recommended)
audio-translate transcribe audio.mp3 --local
audio-translate transcribe audio.mp3 --local --output transcript.txt

# Using LM-Studio (requires Whisper model loaded)
audio-translate transcribe audio.mp3
audio-translate transcribe audio.mp3 --output transcript.txt
```

### Transcribe YouTube video

```bash
# By URL
audio-translate transcribe https://youtu.be/TtBzk06RoS0 --local --output transcript.txt

# By video ID (11 characters)
audio-translate transcribe TtBzk06RoS0 --local --output transcript.txt

# Download full video instead of audio-only
audio-translate transcribe https://youtu.be/video-id --local --download-video
```

### Transcribe + Translate

```bash
# Local audio file
audio-translate translate audio.mp3 --local --to german
audio-translate translate audio.mp3 --local --to english --output result.txt

# YouTube video
audio-translate translate https://youtu.be/video-id --local --to german --output result.txt

# Using LM-Studio for both
audio-translate translate audio.mp3 --to german
audio-translate translate https://youtu.be/video-id --to german --output result.txt
```

### Options

```
--config CONFIG      Path to config file (default: ./config.yaml)
--base-url URL       Override LM-Studio API URL
--model MODEL        Override model name
--output FILE        Save output to file (default: stdout)
--language LANG      Source language hint (for transcription)
--to LANG            Target language (for translation)
--local              Use local Whisper CLI (recommended for YouTube)
--download-video     For YouTube: download full video (default: audio-only)
--verbose            Show detailed logs
```

## Examples

```bash
# Transcribe English audio
audio-translate transcribe podcast.mp3 --language en --local

# Transcribe and translate YouTube video to German
audio-translate translate https://youtu.be/TtBzk06RoS0 --local --to german --output result.txt

# Transcribe English interview and translate to German
audio-translate translate interview.wav --to german --output result.txt

# Use different LM-Studio endpoint
audio-translate transcribe audio.m4a --base-url http://192.168.1.100:1234/v1

# YouTube with full video download (slower, includes subs/metadata)
audio-translate transcribe https://youtu.be/video-id --local --download-video --output transcript.txt
```

## Architecture

- `audio_translator/cli.py` - CLI interface (argparse)
- `audio_translator/audio.py` - ffmpeg wrapper for audio conversion
- `audio_translator/youtube.py` - **NEW** yt-dlp wrapper for YouTube downloads
- `audio_translator/llm.py` - LM-Studio API client
- `audio_translator/whisper_local.py` - Local Whisper CLI wrapper
- `audio_translator/config.py` - Configuration handling

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black audio_translator/
```

## License

MIT
