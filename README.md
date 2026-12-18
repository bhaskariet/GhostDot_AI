# 👻 GhostDot AI

### A tiny floating AI companion. A smarter way to read your screen.

<p align="center">
  <strong>See it. Capture it. Understand it.</strong>
</p>

GhostDot AI is a lightweight Windows desktop application that combines **Google Gemini's AI capabilities with real-time screen image capture** to create a minimal, floating AI assistant.

Designed as a college project, GhostDot captures the Chrome window when requested, analyzes its visible content using Gemini, and displays the result inside a compact, draggable desktop overlay.

Small bubble. Big intelligence. ✨

---

## 🌟 Features

- 👻 **Floating Overlay** – A compact, always-on-top desktop bubble.
- 📸 **One-Click Screen Capture** – Capture the Chrome window using the refresh button.
- 🧠 **Gemini AI Integration** – Uses Google's Gemini API to analyze captured screen content.
- 🔢 **Minimal Answer Display** – Displays option positions without unnecessary explanations.
- 🖱️ **Draggable Interface** – Move GhostDot anywhere on your desktop.
- 🎨 **Minimal Design** – Transparent styling with a clean, modern appearance.
- ⚡ **Standalone Executable** – Package the application into a Windows `.exe` using PyInstaller.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| PyQt6 | Floating desktop interface |
| Google Gemini API | AI-powered image analysis |
| Pillow | Screenshot capture and image processing |
| PyWin32 | Windows window detection and positioning |
| psutil | Process identification |
| PyInstaller | Standalone executable generation |

## ⚙️ How It Works

1. Launch GhostDot AI on Windows.
2. Open a Chrome window containing instructor-approved practice material.
3. Click the refresh icon on the floating bubble.
4. GhostDot captures the Chrome window.
5. The screenshot is sent to Gemini for analysis.
6. Gemini processes the visible question and options.
7. The result appears inside the floating overlay.

```text
       Chrome Window
             |
             v
      Screenshot Capture
             |
             v
        Image Processing
             |
             v
         Gemini API
             |
             v
       Answer Processing
             |
             v
       GhostDot Overlay
```

## 🚀 Getting Started

### Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- Google Gemini API key
- Internet connection
- Google Chrome

### 1. Clone the repository

```bash
git clone  https://github.com/bhaskariet/GhostDot_AI.git                                                                                     
cd GhostDot_AI
```


### 2. Install dependencies

```bash
pip install PyQt6 Pillow google-genai pywin32 psutil
```

### 3. Configure your Gemini API key

Set your API key as a Windows user environment variable.

In PowerShell:

```powershell
[Environment]::SetEnvironmentVariable(
    "GEMINI_API_KEY",
    "YOUR_GEMINI_API_KEY",
    "User"
)
```

Restart your terminal after setting the variable.

**Never upload your actual API key to GitHub.**

### 4. Run GhostDot AI

```bash
python main.py
```

The floating GhostDot interface should appear on your desktop.

## 📦 Build a Standalone EXE

GhostDot AI can be packaged into a standalone Windows executable using PyInstaller.

Install PyInstaller:

```bash
pip install pyinstaller
```

Build the application:

```bash
pyinstaller --noconfirm --clean --onefile --windowed --name GhostDotAI --collect-all google.genai --collect-all google.auth --hidden-import=win32timezone main.py
```

The executable will be generated inside:

```text
dist/GhostDotAI.exe
```

Python does not need to be installed on the recipient's computer to run the packaged application. However, a valid Gemini API key and an internet connection are still required.

## 🔐 Privacy & Security

- Screenshots are processed in memory and are not intentionally saved by the application.
- Captured images are transmitted to Google's Gemini API for analysis.
- API keys should be stored in environment variables, never hardcoded into source code.
- Only use the application with content you are authorized to capture and analyze.

## ⚠️ Limitations

- The application is designed for Windows.
- It analyzes the captured Chrome window image, not the entire webpage's underlying content.
- Content outside the captured window or hidden behind other windows may not be captured reliably.
- Internet access is required for Gemini processing.
- AI-generated results may be inaccurate and should be independently verified.
- Gemini API availability and usage limits may affect response times.

## 🎓 Project Information

**Project Name:** GhostDot AI  
**Project Type:** College / Academic Project  
**Category:** Artificial Intelligence · Desktop Application · Computer Vision

GhostDot AI was developed as an exploration of how AI-powered visual understanding can be integrated into a lightweight desktop application.

The project brings together Python desktop development, image processing, Windows window management, and multimodal AI.

## 💡 Future Improvements

- Multi-monitor support
- Improved window detection and capture reliability
- Customizable overlay themes
- Configurable keyboard shortcuts
- Better error handling and response feedback
- Support for additional AI vision models

---

<p align="center">
  <strong>Made with ❤️, Python, and a little bit of AI magic.</strong>
  <br>
  <br>
  👻 <strong>GhostDot AI</strong>
  <br>
  <em>Small bubble. Big intelligence.</em>
</p>
