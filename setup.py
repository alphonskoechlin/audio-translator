"""Setup script for Audio Translator."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="audio-translator",
    version="0.1.0",
    description="CLI tool for audio transcription and translation using LM-Studio",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Alphons Koechlin",
    python_requires=">=3.8",
    packages=find_packages(),
    install_requires=[
        "requests>=2.28.0",
        "PyYAML>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "audio-translate=audio_translator.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
