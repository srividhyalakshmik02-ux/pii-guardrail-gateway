from pii_gateway.detectors import find_pii
from pii_gateway.masker import mask, unmask


def run_mask(text):
    mapping, counts = {}, {}
    masked = mask(text, find_pii(text), mapping, counts)
    return masked, mapping


def test_masks_nric():
    masked, _mapping = run_mask("My id is S1234567D.")
    assert "S1234567D" not in masked
    assert "[NRIC_1]" in masked


def test_round_trip():
    text = "Call 91234567 or mail a@b.com, id S1234567D"
    masked, mapping = run_mask(text)
    assert unmask(masked, mapping) == text


def test_same_value_same_placeholder():
    masked, _ = run_mask("S1234567D and again S1234567D")
    assert masked == "[NRIC_1] and again [NRIC_1]"


def test_different_values_different_placeholders():
    masked, _ = run_mask("Call 91234567 or 81234567")
    assert "[PHONE_1]" in masked and "[PHONE_2]" in masked


def test_clean_text_unchanged():
    masked, mapping = run_mask("Nothing sensitive here.")
    assert masked == "Nothing sensitive here."
    assert mapping == {}
