from pipeline.pii_redaction import redact_pii

def test_name_removed():
    assert "Jane Smith" not in redact_pii("My mum Jane Smith needs help")

def test_nhs_number_removed():
    assert "943 476 5919" not in redact_pii("Her NHS number is 943 476 5919")

def test_postcode_removed():
    assert "LS6 2AB" not in redact_pii("We live at LS6 2AB")

def test_phone_removed():
    assert "07700 900123" not in redact_pii("Call me on 07700 900123")

def test_medical_terms_kept():
    assert "atrial fibrillation" in redact_pii("The letter mentions atrial fibrillation")