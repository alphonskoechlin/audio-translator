#!/usr/bin/env python3
"""CLI interface for Audio Translator."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .config import Config
from .audio import AudioProcessor
from .llm import LMStudioClient
from .whisper_local import LocalWhisperClient
from .youtube import YouTubeDownloader


def transcribe_command(args):
    """Handle transcribe command."""
    # Load config
    config = Config(args.config)
    
    # Override with CLI args
    if args.base_url:
        config.set("lm_studio.base_url", args.base_url)
    if args.model:
        config.set("lm_studio.model", args.model)
    
    # Initialize components
    audio_processor = AudioProcessor(
        temp_dir=config.get("audio.temp_dir"),
        sample_rate=config.get("audio.sample_rate"),
        output_format=config.get("audio.format")
    )
    
    # Check if input is YouTube URL/ID
    audio_file = args.audio_file
    temp_download = None
    
    if args.audio_file.startswith("http") or (len(args.audio_file) == 11 and "/" not in args.audio_file):
        # Looks like YouTube URL or ID
        if args.verbose:
            print(f"Downloading from YouTube...", file=sys.stderr)
        
        yt_downloader = YouTubeDownloader(temp_dir=config.get("audio.temp_dir"))
        
        try:
            video_info = yt_downloader.get_video_info(args.audio_file)
            if args.verbose:
                print(f"Video: {video_info['title']} ({video_info['duration']}s)", file=sys.stderr)
            
            audio_only = not args.download_video
            temp_download = yt_downloader.download(
                args.audio_file,
                audio_only=audio_only
            )
            audio_file = temp_download
            if args.verbose:
                print(f"Downloaded to: {audio_file}", file=sys.stderr)
        except Exception as e:
            print(f"ERROR: Failed to download from YouTube: {e}", file=sys.stderr)
            sys.exit(1)
    
    # Choose backend: local Whisper or LM-Studio
    if args.local:
        if args.verbose:
            print(f"Using local Whisper (model: {args.model or 'small'})...", file=sys.stderr)
        
        whisper_client = LocalWhisperClient(
            model=args.model or "small"
        )
        
        # Check Whisper health
        if not whisper_client.health_check():
            print("ERROR: Cannot find Whisper CLI", file=sys.stderr)
            print("Install with: pip install openai-whisper", file=sys.stderr)
            sys.exit(1)
    else:
        if args.verbose:
            print(f"Using LM-Studio at {config.get('lm_studio.base_url')}...", file=sys.stderr)
        
        llm_client = LMStudioClient(
            base_url=config.get("lm_studio.base_url"),
            model=config.get("lm_studio.model"),
            timeout=config.get("lm_studio.timeout")
        )
        
        # Check LM-Studio health
        if not llm_client.health_check():
            print(f"ERROR: Cannot connect to LM-Studio at {config.get('lm_studio.base_url')}", file=sys.stderr)
            print("Make sure LM-Studio is running and the API is enabled.", file=sys.stderr)
            print("Or use --local to use local Whisper CLI instead.", file=sys.stderr)
            sys.exit(1)
    
    # Convert audio
    if args.verbose:
        print(f"Converting audio file: {args.audio_file}", file=sys.stderr)
    
    try:
        converted_audio = audio_processor.convert(audio_file)
        
        if args.verbose:
            duration = audio_processor.get_duration(converted_audio)
            print(f"Audio duration: {duration:.1f}s", file=sys.stderr)
            print("Transcribing...", file=sys.stderr)
        
        # Transcribe
        if args.local:
            transcript = whisper_client.transcribe(
                converted_audio,
                language=args.language
            )
        else:
            transcript = llm_client.transcribe(
                converted_audio,
                language=args.language
            )
        
        # Cleanup temp file
        audio_processor.cleanup(converted_audio)
        
        # Cleanup YouTube download if applicable
        if temp_download:
            audio_processor.cleanup(temp_download)
        
        # Output result
        if args.output:
            with open(args.output, "w") as f:
                f.write(transcript)
            if args.verbose:
                print(f"Transcription saved to: {args.output}", file=sys.stderr)
        else:
            print(transcript)
        
        return 0
    
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        # Cleanup on error
        if temp_download:
            audio_processor.cleanup(temp_download)
        return 1


def translate_command(args):
    """Handle translate command (transcribe + translate)."""
    # Load config
    config = Config(args.config)
    
    # Override with CLI args
    if args.base_url:
        config.set("lm_studio.base_url", args.base_url)
    if args.model:
        config.set("lm_studio.model", args.model)
    
    # Initialize components
    audio_processor = AudioProcessor(
        temp_dir=config.get("audio.temp_dir"),
        sample_rate=config.get("audio.sample_rate"),
        output_format=config.get("audio.format")
    )
    
    # Check if input is YouTube URL/ID
    audio_file = args.audio_file
    temp_download = None
    
    if args.audio_file.startswith("http") or (len(args.audio_file) == 11 and "/" not in args.audio_file):
        # Looks like YouTube URL or ID
        if args.verbose:
            print(f"Downloading from YouTube...", file=sys.stderr)
        
        yt_downloader = YouTubeDownloader(temp_dir=config.get("audio.temp_dir"))
        
        try:
            video_info = yt_downloader.get_video_info(args.audio_file)
            if args.verbose:
                print(f"Video: {video_info['title']} ({video_info['duration']}s)", file=sys.stderr)
            
            audio_only = not args.download_video
            temp_download = yt_downloader.download(
                args.audio_file,
                audio_only=audio_only
            )
            audio_file = temp_download
            if args.verbose:
                print(f"Downloaded to: {audio_file}", file=sys.stderr)
        except Exception as e:
            print(f"ERROR: Failed to download from YouTube: {e}", file=sys.stderr)
            sys.exit(1)
    
    # For translation, we need LM-Studio for the translation step
    llm_client = LMStudioClient(
        base_url=config.get("lm_studio.base_url"),
        model=config.get("lm_studio.model"),
        timeout=config.get("lm_studio.timeout")
    )
    
    # Choose transcription backend
    if args.local:
        if args.verbose:
            print(f"Using local Whisper for transcription (model: {args.model or 'small'})...", file=sys.stderr)
        
        whisper_client = LocalWhisperClient(model=args.model or "small")
        
        if not whisper_client.health_check():
            print("ERROR: Cannot find Whisper CLI", file=sys.stderr)
            sys.exit(1)
    else:
        if args.verbose:
            print(f"Using LM-Studio for transcription...", file=sys.stderr)
    
    # Check LM-Studio health (needed for translation)
    if args.verbose:
        print(f"Checking LM-Studio at {config.get('lm_studio.base_url')}...", file=sys.stderr)
    
    if not llm_client.health_check():
        print(f"ERROR: Cannot connect to LM-Studio at {config.get('lm_studio.base_url')}", file=sys.stderr)
        print("LM-Studio is required for translation.", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Convert audio
        if args.verbose:
            print(f"Converting audio file: {audio_file}", file=sys.stderr)
        
        converted_audio = audio_processor.convert(audio_file)
        
        if args.verbose:
            duration = audio_processor.get_duration(converted_audio)
            print(f"Audio duration: {duration:.1f}s", file=sys.stderr)
            print("Transcribing...", file=sys.stderr)
        
        # Transcribe
        if args.local:
            transcript = whisper_client.transcribe(
                converted_audio,
                language=args.language
            )
        else:
            transcript = llm_client.transcribe(
                converted_audio,
                language=args.language
            )
        
        # Cleanup temp file
        audio_processor.cleanup(converted_audio)
        
        if args.verbose:
            print(f"Translating to {args.to}...", file=sys.stderr)
        
        # Translate
        translation = llm_client.translate(
            transcript,
            target_language=args.to,
            source_language=args.language
        )
        
        # Output result
        if args.output:
            with open(args.output, "w") as f:
                f.write(translation)
            if args.verbose:
                print(f"Translation saved to: {args.output}", file=sys.stderr)
        else:
            print(translation)
        
        return 0
    
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        # Cleanup on error
        if temp_download:
            audio_processor.cleanup(temp_download)
        return 1


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Audio Translator - Transcribe and translate audio (local files or YouTube) using LM-Studio/Whisper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s transcribe audio.mp3
  %(prog)s transcribe audio.mp3 --output transcript.txt --local
  %(prog)s transcribe https://youtu.be/TtBzk06RoS0 --local --output transcript.txt
  %(prog)s transcribe TtBzk06RoS0 --local --output transcript.txt
  %(prog)s transcribe https://youtu.be/video-id --download-video
  %(prog)s translate audio.wav --to german --output result.txt
  %(prog)s translate podcast.m4a --language en --to french
  %(prog)s translate https://youtu.be/video-id --local --to german --output result.txt
        """
    )
    
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to config file (default: config.yaml)"
    )
    parser.add_argument(
        "--base-url",
        help="Override LM-Studio API base URL"
    )
    parser.add_argument(
        "--model",
        help="Override model name"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed logs"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Transcribe command
    transcribe_parser = subparsers.add_parser(
        "transcribe",
        help="Transcribe audio to text"
    )
    transcribe_parser.add_argument(
        "audio_file",
        help="Path to audio file, YouTube URL, or YouTube video ID"
    )
    transcribe_parser.add_argument(
        "--output", "-o",
        help="Output file (default: stdout)"
    )
    transcribe_parser.add_argument(
        "--language",
        help="Source language hint (e.g., en, de, fr)"
    )
    transcribe_parser.add_argument(
        "--local",
        action="store_true",
        help="Use local Whisper CLI instead of LM-Studio"
    )
    transcribe_parser.add_argument(
        "--download-video",
        action="store_true",
        help="For YouTube inputs: download full video instead of audio only"
    )
    transcribe_parser.set_defaults(func=transcribe_command)
    
    # Translate command
    translate_parser = subparsers.add_parser(
        "translate",
        help="Transcribe and translate audio"
    )
    translate_parser.add_argument(
        "audio_file",
        help="Path to audio file, YouTube URL, or YouTube video ID"
    )
    translate_parser.add_argument(
        "--to",
        required=True,
        help="Target language (e.g., german, english, french)"
    )
    translate_parser.add_argument(
        "--output", "-o",
        help="Output file (default: stdout)"
    )
    translate_parser.add_argument(
        "--language",
        help="Source language hint (e.g., en, de, fr)"
    )
    translate_parser.add_argument(
        "--local",
        action="store_true",
        help="Use local Whisper for transcription (LM-Studio still needed for translation)"
    )
    translate_parser.add_argument(
        "--download-video",
        action="store_true",
        help="For YouTube inputs: download full video instead of audio only"
    )
    translate_parser.set_defaults(func=translate_command)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
