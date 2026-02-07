<p align="center">
  <img src="app.png" alt="EchoParrot Icon" width="150">
</p>

<h1 align="center">EchoParrot</h1>

<p align="center">
  A lightweight, floating Text-to-Speech (TTS) utility powered by the Microsoft Edge TTS engine.
</p>

EchoParrot is designed for users who need to consume text while multitasking. It offers a sophisticated, non-intrusive way to listen to content with high-quality vocal synthesis. Designed for users who need to consume text while multitasking, it offers a sophisticated, non-intrusive way to listen to content with high-quality vocal synthesis.

## Key Features

- **High-Fidelity Audio** — Leverages Microsoft Edge's neural TTS for exceptionally natural and human-like voices.
- **Translucent Floating UI** — Features a modern, semi-transparent window that stays on top of other apps, allowing you to monitor text while working without blocking your view.
- **Customizable Playback Speed** — Precisely adjust the narration speed from -50% to +50% to match your listening pace.
- **Seamless Controls** — Easily paste text and manage playback with intuitive Start and Stop functions.

## Tech Stack

| Component | Technology |
|-----------|------------|
| **TTS Engine** | Microsoft Edge TTS (`edge-tts`) |
| **UI Framework** | Python Tkinter |
| **Theme** | Modern Dark / Translucent |
| **Packaging** | PyInstaller |
| **Voice** | en-US-AriaNeural |

## How to Use

1. Launch the application to see the floating window.
2. Paste your desired text into the input area.
3. Adjust the speed slider to your preference.
4. Click **Play** to start the narration. You can drag the window anywhere on your screen.

## System Requirements

- Windows
- Python 3.7+

## Installation

1. Clone the repository:
```bash
git clone https://github.com/hanabi3558/EchoParrot.git
cd EchoParrot
```

2. Install dependencies:
```bash
pip install edge-tts
```

3. Run:
```bash
python echo_parrot.py
```

Or use the pre-built executable:
```bash
dist/EchoParrot.exe
```

## Build from Source

```bash
pyinstaller EchoParrot.spec
```

The executable will be generated in the `dist/` directory.

## License

This project is licensed under the MIT License.

## Contributing

Issues and Pull Requests are welcome!
