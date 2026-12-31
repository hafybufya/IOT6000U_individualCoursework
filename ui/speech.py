"""Read-aloud button for assistant replies, using the browser's Web Speech API.

- Runs entirely in the user's browser: no extra API calls and no cost.
- LOCAL_VOICES_ONLY = True means only on-device voices are used. Some browsers
  (e.g. Chrome's "Google ..." voices) send text to an online service; those are
  skipped so the privacy claim stays true. If no on-device voice exists for the
  language, the button explains this instead of speaking.
"""
import json

import streamlit as st
import streamlit.components.v1 as components

from pipeline.speech import prepare_for_speech
from ui.theme import THEMES

LOCAL_VOICES_ONLY = True
SPEEDS = {"Slow": 0.8, "Normal": 1.0, "Fast": 1.2}


def _safe_json(value) -> str:
    # json.dumps escapes quotes; also stop "</script>" in a reply closing the tag.
    return json.dumps(value).replace("</", "<\\/")


def build_read_aloud_html(text: str, lang: str, rate: float, accent: str) -> str:
    spoken = prepare_for_speech(text)
    return f"""
<div style="font-family: sans-serif; display:flex; gap:8px; align-items:center;">
  <button id="play" aria-label="Read this reply aloud"
    style="border:1.5px solid {accent}; color:{accent}; background:#fff; border-radius:999px;
           padding:4px 14px; font-weight:600; cursor:pointer;">🔊 Read aloud</button>
  <button id="stop" aria-label="Stop reading"
    style="border:1px solid #bbb; color:#555; background:#fff; border-radius:999px;
           padding:4px 12px; cursor:pointer;">⏹ Stop</button>
  <span id="msg" style="font-size:12px; color:#666;"></span>
</div>
<script>
(function () {{
  const text = {_safe_json(spoken)};
  const lang = {_safe_json(lang)};
  const rate = {_safe_json(rate)};
  const localOnly = {_safe_json(LOCAL_VOICES_ONLY)};
  const msg = document.getElementById("msg");
  const synth = window.speechSynthesis;

  if (!synth || !text) {{
    document.getElementById("play").disabled = true;
    msg.textContent = synth ? "" : "Read-aloud is not supported in this browser.";
    return;
  }}

  function pickVoice() {{
    const base = lang.split("-")[0];
    const voices = synth.getVoices().filter(v => !localOnly || v.localService);
    return voices.find(v => v.lang === lang)
        || voices.find(v => v.lang.replace("_", "-").startsWith(base))
        || null;
  }}

  document.getElementById("play").onclick = function () {{
    synth.cancel();
    const voice = pickVoice();
    if (!voice) {{
      msg.textContent = "No on-device voice for this language. You can add one in your device's speech settings.";
      return;
    }}
    const u = new SpeechSynthesisUtterance(text);
    u.voice = voice; u.lang = voice.lang; u.rate = rate;
    u.onstart = () => msg.textContent = "Reading...";
    u.onend = () => msg.textContent = "";
    u.onerror = () => msg.textContent = "";
    synth.speak(u);
  }};
  document.getElementById("stop").onclick = function () {{
    synth.cancel(); msg.textContent = "";
  }};
  // Voices load asynchronously in some browsers.
  synth.onvoiceschanged = () => {{}};
  synth.getVoices();
}})();
</script>
"""


def tts_settings() -> None:
    """Sidebar controls. Values persist across pages via session state."""
    st.session_state.setdefault("tts_enabled", True)
    st.session_state.setdefault("tts_speed", "Normal")
    # Re-assigning keeps widget values when switching pages (Streamlit cleans
    # up widget state for widgets that are not on the current page).
    st.session_state["tts_enabled"] = st.session_state["tts_enabled"]
    st.session_state["tts_speed"] = st.session_state["tts_speed"]
    st.subheader("🔊 Read aloud")
    st.toggle("Show read-aloud buttons", key="tts_enabled")
    st.selectbox("Reading speed", list(SPEEDS), key="tts_speed")
    st.caption(
        "Uses your device's built-in voices, so replies are not sent anywhere "
        "to be read. Available languages depend on your device."
    )


def read_aloud_button(text: str, lang: str, mode: str) -> None:
    if not st.session_state.get("tts_enabled", True) or not prepare_for_speech(text):
        return
    rate = SPEEDS.get(st.session_state.get("tts_speed", "Normal"), 1.0)
    accent = THEMES.get(mode, THEMES["general"])["accent"]
    components.html(build_read_aloud_html(text, lang, rate, accent), height=44)
