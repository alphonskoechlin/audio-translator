# Installation Guide

## Prerequisites

### 1. Install ffmpeg

```bash
brew install ffmpeg
```

### 2. Install Python dependencies

```bash
pip3 install --break-system-packages PyYAML requests
```

### 3. Install LM-Studio

Download from [https://lmstudio.ai](https://lmstudio.ai)

**Models to download in LM-Studio:**
- **For transcription:** Any Whisper model (e.g., `whisper-large-v3`)
- **For translation:** Any chat model (e.g., `llama-3.2`, `mistral`)

**Enable API Server:**
1. Open LM-Studio
2. Go to "Local Server" tab
3. Load your model
4. Click "Start Server"
5. Default URL: `http://localhost:1234`

## Usage

### Quick Start (no installation)

Run directly from the repository:

```bash
cd ~/code/audio-translator
./audio-translate --help
```

### Commands

#### Transcribe audio to text

```bash
./audio-translate transcribe audio.mp3
./audio-translate transcribe audio.mp3 --output transcript.txt
./audio-translate transcribe audio.wav --language de --verbose
```

#### Transcribe + Translate

```bash
./audio-translate translate audio.mp3 --to german
./audio-translate translate podcast.m4a --language en --to french --output result.txt
```

### Configuration

Create `config.yaml` (optional):

```bash
cp config.yaml.example config.yaml
# Edit config.yaml with your settings
```

Default config:
```yaml
lm_studio:
  base_url: "http://localhost:1234/v1"
  model: "whisper-1"
  timeout: 300

audio:
  temp_dir: "/tmp/audio-translator"
  sample_rate: 16000
  format: "wav"
```

### Command-line Options

```
Global options:
  --config PATH         Path to config file
  --base-url URL        Override LM-Studio API URL
  --model NAME          Override model name
  --verbose, -v         Show detailed logs

Transcribe options:
  --language LANG       Source language hint (en, de, fr, etc.)
  --output FILE         Save to file (default: stdout)

Translate options:
  --to LANG             Target language (required)
  --language LANG       Source language hint
  --output FILE         Save to file (default: stdout)
```

## Troubleshooting

### "Cannot connect to LM-Studio"

1. Make sure LM-Studio is running
2. Check that the Local Server is started
3. Verify the URL: `http://localhost:1234`
4. Try a different port if needed: `--base-url http://localhost:XXXX/v1`

### "ffmpeg not found"

Install ffmpeg:
```bash
brew install ffmpeg
```

### "ModuleNotFoundError: No module named 'yaml'"

Install Python dependencies:
```bash
pip3 install --break-system-packages PyYAML requests
```

### Slow transcription

- Use a smaller Whisper model (e.g., `whisper-base` instead of `whisper-large`)
- Ensure LM-Studio has enough RAM
- Check CPU/GPU usage in LM-Studio

## For Alphons (Clawdbot Integration)

Use directly from Python:

```python
import sys
sys.path.insert(0, "/Users/alphons/code/audio-translator")

from audio_translator.config import Config
from audio_translator.audio import AudioProcessor
from audio_translator.llm import LMStudioClient

# Use the classes directly
config = Config("config.yaml")
audio_processor = AudioProcessor(temp_dir="/tmp/audio")
llm_client = LMStudioClient(base_url="http://localhost:1234/v1")

# Transcribe
converted_audio = audio_processor.convert("audio.mp3")
transcript = llm_client.transcribe(converted_audio)
audio_processor.cleanup(converted_audio)

print(transcript)
```

Or use exec tool:
```bash
cd ~/code/audio-translator && ./audio-translate transcribe audio.mp3
```
