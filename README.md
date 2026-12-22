# Pixel Beam Studio — GitHub Actions APK & EXE Builder

Is repository mein **Pixel Beam Studio** (`www/index.html`) aur **OpenPixel AI Agent** (`backend/openpixel_ai_agent.py`) dono shamil hain, sath hi aik automatic **GitHub Actions Workflow** (`.github/workflows/build-apk-exe.yml`) jo cloud par directly **Android `.apk`** aur **Windows `.exe`** build karta hai.

## GitHub par Upload aur Build Karne ka Tariqa

1. GitHub par aik **New Repository** banayein (e.g. `pixel-beam-studio`).
2. Is ZIP file ko unzip karein aur andar ki saari files aur folders (`.github` folder samait!) apni repository mein push ya upload karein.
   - **Tip:** Agar web browser se upload kar rahe hain to make sure `.github/workflows/build-apk-exe.yml` zaroor upload ho, ya `git push` use karein:
     ```bash
     git init
     git add .
     git commit -m "Initial Pixel Beam Studio APK & EXE workflow"
     git branch -M main
     git remote add origin https://github.com/<YOUR-USERNAME>/<YOUR-REPO>.git
     git push -u origin main
     ```
3. Push karte hi GitHub par **Actions** tab open karein — **"Build Android APK & Windows EXE"** workflow khud chal parega (ya aap **"Run workflow"** button se manually bhi chala sakte hain).
4. Build complete hone par (approx. 4–7 minutes), workflow run ke niche **Artifacts** section mein 2 downloads milenge:
   - **`PixelBeamStudio-Android-APK`** → `PixelBeamStudio-debug.apk` (Android phone par direct install karein)
   - **`PixelBeamStudio-Windows-EXE`** → `PixelBeamStudio-Portable-1.0.0.exe` (bina install kiye chalayein) aur `PixelBeamStudio-Setup-1.0.0.exe` (installer)

## Kya Shamil Hai

- **Windows EXE**: Electron desktop app ke andar `www/index.html` chalta hai aur bundled `pixelbeam_backend.exe` (PyInstaller se bana hua) app start hone par automatically background mein port `8765` par start ho jata hai aur app band karne par khud band ho jata hai.
- **Android APK**: Capacitor 6 ke zariye `www/index.html` ko native Android WebView app mein wrap kiya gaya hai (audio, storage/media aur local Wi-Fi cleartext permissions ke sath).
