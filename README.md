# Audio Translator

CLI tool for macOS to translate/transcribe audio files using LM-Studio and ffmpeg.

## Features

- 🎙️ Audio transcription via Whisper (LM-Studio)
- 🌍 Translation to any language via LLM
- 🔧 Automatic audio format conversion (ffmpeg)
- ⚙️ Configurable LM-Studio API endpoint
- 📝 Output to text file or stdout

## Requirements

- Python 3.8+
- ffmpeg (`brew install ffmpeg`)
- **Option 1 (Recommended):** Local Whisper CLI (`pip install openai-whisper`)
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

### Transcribe audio file

```bash
# Using local Whisper (default, recommended)
audio-translate transcribe audio.mp3 --local
audio-translate transcribe audio.mp3 --local --output transcript.txt

# Using LM-Studio (requires Whisper model loaded)
audio-translate transcribe audio.mp3
audio-translate transcribe audio.mp3 --output transcript.txt
```

### Transcribe + Translate

```bash
# Using local Whisper for transcription, LM-Studio for translation
audio-translate translate audio.mp3 --local --to german
audio-translate translate audio.mp3 --local --to english --output result.txt

# Using LM-Studio for both
audio-translate translate audio.mp3 --to german
audio-translate translate audio.mp3 --to english --output result.txt
```

### Options

```
--config CONFIG    Path to config file (default: ./config.yaml)
--base-url URL     Override LM-Studio API URL
--model MODEL      Override model name
--output FILE      Save output to file (default: stdout)
--language LANG    Source language hint (for transcription)
--to LANG          Target language (for translation)
--verbose          Show detailed logs
```

## Examples

```bash
# Transcribe English audio
audio-translate transcribe podcast.mp3 --language en

# Transcribe and translate to German
audio-translate translate interview.wav --to german --output result.txt

# Use different LM-Studio endpoint
audio-translate transcribe audio.m4a --base-url http://192.168.1.100:1234/v1
```

## Architecture

- `audio_translator/cli.py` - CLI interface (argparse)
- `audio_translator/audio.py` - ffmpeg wrapper for audio conversion
- `audio_translator/llm.py` - LM-Studio API client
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
