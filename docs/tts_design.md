# Text-to-speech (read aloud): design notes (v4)

## What it does
Every assistant reply has a **🔊 Read aloud** and **⏹ Stop** button. The sidebar has an
on/off toggle and a reading speed (Slow / Normal / Fast). Crisis replies, injection
refusals, demo replies and AI replies can all be read aloud.

## How it works
1. `pipeline/speech.py` (pure Python, unit tested) prepares the text:
   - redaction placeholders become natural phrases ("[REDACTED NAME]" -> "the person you mentioned")
   - Markdown, emoji and HTML are removed; "A&E" becomes "A and E"
   - helpline numbers are read digit by digit ("116 123" -> "1 1 6, 1 2 3")
   - a language code is chosen from the Translation Lounge picker, or guessed from the script
2. `ui/speech.py` renders a small HTML component that calls the browser's
   **Web Speech API** (`speechSynthesis`).

## Why the browser voice, not OpenAI TTS
| | Browser Web Speech API (chosen) | OpenAI TTS |
|---|---|---|
| Cost | Free | Charged per character |
| Data flow | None if on-device voices are used | Reply text sent to OpenAI again |
| Works in demo mode | Yes | No |
| Voice quality / languages | Depends on the device | Consistent, many languages |

## Privacy safeguard
`LOCAL_VOICES_ONLY = True` in `ui/speech.py` means only voices with `localService = true`
are used. Some browsers (e.g. Chrome's "Google ..." voices) are online services; these are
skipped. If no on-device voice exists for the language, the user sees a message instead.
No new data leaves the app, so the architecture's trust boundary is unchanged.

## Known limitations 
- Voice availability depends on the operating system. On macOS, extra voices (e.g. Polish)
  can be added in System Settings > Accessibility > Spoken Content. Urdu, Somali and
  Punjabi voices may not be available on many devices.
- Latin-script languages (e.g. Polish typed with "Same as my message") cannot be detected
  from the script and are read with an English voice. Choosing the reply language in the
  Translation Lounge fixes this.
- Speech is not automatic: the user presses the button (avoids surprise audio in public
  and respects browser autoplay rules).
- Not tested with screen readers; future work: WCAG 2.2 audit.
- Speech input (STT) is out of scope: see the report's future work section.

## Manual test checklist (record results in the report)
| # | Browser | Test | Expected | Result |
|---|---|---|---|---|
| T1 | Safari (macOS) | Read aloud an English reply | Spoken in a British voice | |
| T2 | Chrome (macOS) | Same | Spoken in an on-device voice (not "Google ...") | |
| T3 | Any | Read aloud the crisis reply | "nine nine nine", "one one six, one two three" | |
| T4 | Any | Translation Lounge, reply language Polish | Polish voice, or "no on-device voice" message | |
| T5 | Any | Press Stop mid-sentence | Speech stops | |
| T6 | Any | Toggle read-aloud off | Buttons disappear | |
| T7 | Any | Slow / Fast speed | Noticeably slower / faster | |
