from pipeline.guardrails import (
    contains_crisis_language,
    redact_obvious_pii,
    redact_obvious_pii,
)

def test_detects_example_crisis_phrase(): 
    assert contains_crisis_language("I want to end my life") is True


def test_ordinary_message_not_flagged(): 
    assert contains_crisis_language("I need help writing an email") is False

def test_redacts_email(): 
    result = redact_obvious_pii("Email me at example@example.com") 
    assert "example@example.com" not in result 
    assert "[REDACTED EMAIL]" in result 


def test_detects_example_crisis_phrase():
    assert contains_crisis_language("I want to end my life") is True

def test_ordinary_message_not_flagged():
    assert contains_crisis_language("I need help writing an email") is False


def test_redacts_email():
    result = redact_obvious_pii("Email me at example@example.com")
    assert "example@example.com" not in result
    assert "[REDACTED EMAIL]" in result
