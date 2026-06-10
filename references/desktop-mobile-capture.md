# Desktop And Mobile Capture

Read this reference before capturing desktop or mobile projects.

## Desktop

Ask for explicit consent before capture. Identify the target app, PID, window title, and window handle/window ID.

Allowed:
- Windows: capture a specific HWND with `scripts/capture-windows-window.ps1`.
- macOS: capture a specific Window ID with `scripts/capture-macos-window.sh`.

Not allowed:
- Full-screen capture.
- Display-wide region capture.
- Clipboard screenshot capture.
- Capturing an emulator/device window through the desktop.
- Falling back to broad capture if the target window cannot be found.

Windows examples:

```powershell
powershell -ExecutionPolicy Bypass -File C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-windows-window.ps1 -List
powershell -ExecutionPolicy Bypass -File C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-windows-window.ps1 -Hwnd 0x001F0A92 -Out docs/assets/screenshots/app-window.png -ConfirmedTarget
powershell -ExecutionPolicy Bypass -File C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-windows-window.ps1 -ProcessId 1234 -Title "Acme" -Out docs/assets/screenshots/app-window.png -ConfirmedTarget
```

macOS example:

```bash
bash C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-macos-window.sh --window-id 12345 --out docs/assets/screenshots/app-window.png --confirmed-target
```

If a safe window ID cannot be determined, ask the user to provide the exact target or use a web/component preview instead.

## Android

Use only a specified test device or emulator serial. Never capture the host desktop or emulator chrome.

```bash
python C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-android-device.py --list
python C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-android-device.py --serial emulator-5554 --out docs/assets/screenshots/android-home.png --confirmed-target
```

The script refuses to capture without `--serial` and `--confirmed-target`.

## iOS Simulator

Use only a specified simulator UDID.

```bash
python C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-ios-simulator.py --list
python C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-ios-simulator.py --udid AAAAAAAA-BBBB-CCCC-DDDD-EEEEEEEEEEEE --out docs/assets/screenshots/ios-home.png --confirmed-target
```

The script refuses to capture without `--udid` and `--confirmed-target`.
