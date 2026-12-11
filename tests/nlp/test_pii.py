from nlp.preprocess import mask_pii, preprocess


def m(t):
    return mask_pii(t)[0]


def test_email():
    assert m("mail me at john.doe@gmail.com now") == "mail me at [EMAIL] now"


def test_upi_not_email():
    assert m("pay shreya@okicici please") == "pay [UPI] please"


def test_indian_phone_variants():
    for p in ["9876543210", "+91 98765 43210", "+91-9876543210", "98765-43210", "09876543210"]:
        assert m(f"call {p} today") == "call [PHONE] today", p


def test_generic_phone():
    assert m("call 555-123-4567 now") == "call [PHONE] now"
    assert m("call +1 (415) 555 2671 now") == "call [PHONE] now"


def test_card_luhn():
    assert m("card 4111 1111 1111 1111 charged") == "card [CARD] charged"
    assert m("ref 1234 5678 1234 5678") == "ref 1234 5678 1234 5678"  # fails Luhn


def test_aadhaar_pan():
    assert m("aadhaar 2345 6789 0123") == "aadhaar [ID]"
    assert m("PAN ABCDE1234F ok") == "PAN [ID] ok"


def test_names_with_title():
    assert m("Thanks Mr. Sharma for help") == "Thanks [NAME] for help"
    assert m("my name is Priya Kulkarni and I ordered") == "my name is [NAME] and I ordered"


def test_no_false_positives():
    for t in ["cancel purchase370795561790", "paid $1000 in 2026", "2001 KTM Duke", "10 or 12 bucks",
              "1080p tv, 2 hours long", "order on 2026-12-05", "I have 3 cats"]:
        assert m(t) == t, t


def test_counts():
    _, c = mask_pii("a@b.com 9876543210 c@d.org")
    assert c == {"EMAIL": 2, "PHONE": 1}


def test_preprocess_combined():
    r = preprocess("<b>Great</b> app!!!!! call 9876543210 or mail a@b.com https://x.com")
    assert r["clean_text"] == "Great app!!! call [PHONE] or mail [EMAIL]"
    assert r["language"] == "en" and r["pii"] == {"EMAIL": 1, "PHONE": 1}
    assert preprocess("   ")["text_hash"] is None
