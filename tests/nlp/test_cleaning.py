from nlp.preprocess import clean_text, text_hash, clean_record, dedupe


def test_html_and_entities():
    assert clean_text("<p>Great &amp; fast<br/>service</p>") == "Great & fast service"


def test_urls_removed():
    assert clean_text("see https://x.com/a?b=1 and www.foo.com ok") == "see and ok"


def test_placeholder_removed():
    assert clean_text("cancel purchase {{Order Number}}, please") == "cancel purchase , please"


def test_literal_escapes():
    assert clean_text(r"line1\n\nline2 \"quoted\" jalape\u00f1o") == 'line1 line2 "quoted" jalapeño'


def test_elongation_keeps_numbers():
    assert clean_text("soooooo goood!!!!!!") == "soo good!!!"
    assert clean_text("paid 1000 rupees") == "paid 1000 rupees"


def test_emoji_and_case_kept():
    assert clean_text("WORST app 😡") == "WORST app 😡"
    assert clean_text("😲😲") == "😲😲"


def test_hindi_kept():
    assert clean_text("गूड सर्विस फास्ट सर्विस") == "गूड सर्विस फास्ट सर्विस"


def test_empty_and_nonstring():
    assert clean_text(None) == ""
    assert clean_text(float("nan")) == ""
    assert clean_text("   \n ") == ""


def test_hash_case_and_space_insensitive():
    assert text_hash("Good  App") == text_hash("good app")
    assert text_hash("good app") != text_hash("bad app")


def test_dedupe():
    rows = [clean_record({"text": t}) for t in ["Good app", "good  APP", "", None, "Bad app"]]
    out = dedupe(rows)
    assert [r["clean_text"] for r in out] == ["Good app", "Bad app"]
