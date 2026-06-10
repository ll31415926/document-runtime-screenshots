# Privacy And Scope

Use this reference when a screenshot may include private content, desktop UI, real user data, browser tabs, device screens, or anything outside the running project.

## Consent

For desktop and mobile screenshots, ask for explicit consent at action time unless the user's current message already grants consent for the exact target.

Good confirmation wording:

```text
I can capture only the window titled "Acme Desktop" from PID 1234 using HWND 0x001F0A92. This will not capture the full desktop. Please confirm I may take this screenshot.
```

```text
I can capture only Android device emulator-5554 with adb -s emulator-5554. Please confirm I may take this test-device screenshot.
```

## Blocked Capture Methods

Do not use:
- Full-screen desktop screenshots.
- Clipboard screenshots.
- Display-wide screenshots.
- Host monitor region screenshots.
- Windows PrintScreen.
- macOS `screencapture -c`.
- macOS `screencapture` without `-l <window_id>` for desktop app capture.
- Screenshots of an emulator window through the host desktop.

## Sensitive Content Checklist

Before capture, look for:
- API keys, auth tokens, passwords, one-time codes, session IDs.
- Real names, emails, addresses, phone numbers, account IDs.
- Browser tabs, notifications, terminals, private files, chat windows.
- Production data or customer data.
- Payment, medical, legal, HR, or financial records.

If any item may appear, ask the user to switch to fixture/demo data or sanitize the state before capture.

## Refusal Pattern

If the only available method captures too much, stop with a short explanation:

```text
I cannot safely capture this because I only have a full-screen/desktop-wide method available. Please provide a target window ID, PID/title pair, or a test device ID so I can capture only the intended app.
```
