from nlp.preprocess import detect_language


def lang(t):
    return detect_language(t)[0]


def test_english():
    assert lang("The food was cold and the service was very slow") == "en"
    assert lang("This is a great movie, I would recommend it to anyone") == "en"


def test_short_english_low_confidence():
    assert detect_language("superb") == ("en", 0.5)
    assert detect_language("good app") == ("en", 0.5)


def test_emoji_only_is_undetermined():
    assert detect_language("😲😲") == ("und", 0.0)
    assert detect_language("") == ("und", 0.0)
    assert detect_language(None) == ("und", 0.0)


def test_hindi_devanagari():
    assert lang("गूड सर्विस फास्ट सर्विस") == "hi"


def test_marathi_markers():
    assert lang("सेवा खूप चांगली आहे आणि मला आवडली") == "mr"


def test_hinglish():
    assert lang("bahut achcha hua") == "hi-Latn"
    assert lang("rider aapka delivery mark kr k khud order kha jata h last mai refund de dnge") == "hi-Latn"


def test_italian():
    assert lang("Questo dvd è musica e teatro, la collaborazione rende questo dvd imperdibile e davvero bellissimo") == "it"
