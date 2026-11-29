from pii_gateway.detectors import valid_nric, find_pii


def test_valid_nric():
    assert valid_nric("S1234567D")
    assert not valid_nric("S1234567A")


def test_find_pii():
    text = "Call 91234567 or mail a@b.com, id S1234567D"
    types = [f[0] for f in find_pii(text)]
    assert types == ["PHONE", "EMAIL", "NRIC"]


def test_clean_text():
    assert find_pii("Nothing sensitive here 2026") == []
