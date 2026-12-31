from pipeline.guardrails import crisis_signposting_response
from pipeline.speech import prepare_for_speech, speech_language
from ui.speech import build_read_aloud_html


def test_placeholders_read_naturally():
    spoken = prepare_for_speech("You could ask [REDACTED NAME] to call [REDACTED PHONE].")
    assert "REDACTED" not in spoken
    assert "the person you mentioned" in spoken


def test_markdown_removed():
    spoken = prepare_for_speech("**Call 999** now.\n\n- Step one\n- *Step two*\n\n---")
    for symbol in ("**", "*", "---", "- "):
        assert symbol not in spoken


def test_helpline_numbers_read_digit_by_digit():
    spoken = prepare_for_speech("Call Samaritans on 116 123 or NHS 111.")
    assert "1 1 6, 1 2 3" in spoken
    assert "1 1 1" in spoken


def test_ordinary_numbers_left_alone():
    assert "85 year old" in prepare_for_speech("My 85 year old mum")


def test_crisis_response_is_speakable():
    spoken = prepare_for_speech(crisis_signposting_response())
    assert "9 9 9" in spoken
    assert "A and E" in spoken
    assert "**" not in spoken


def test_empty_text():
    assert prepare_for_speech("   ") == ""


def test_language_from_picker():
    assert speech_language("Dzień dobry", "Polish") == "pl-PL"


def test_language_from_script():
    assert speech_language("ذیابیطس ایک بیماری ہے") == "ur-PK"


def test_language_defaults_to_english():
    assert speech_language("Hello", "Same as my message") == "en-GB"


def test_html_cannot_break_out_of_script():
    html = build_read_aloud_html('Hi </script><script>alert(1)</script>', "en-GB", 1.0, "#000")
    assert "alert(1)</script>" not in html
