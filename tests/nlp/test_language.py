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


def test_short_marathi_latin():
    assert detect_language("mast ahye") == ("mr-Latn", 0.7)
    assert lang("khup chhan service aahe") == "mr-Latn"


def test_short_hinglish_strong_marker():
    assert lang("bht ach app h") == "hi-Latn"
    assert lang("bakwas service") == "hi-Latn"


def test_short_english_not_flagged():
    for t in ["superb", "good app", "Best", "the mast of the ship", "delivery was late again", "I have not received it"]:
        assert lang(t) == "en", t


def test_short_english_not_misread_as_other_language():
    # langdetect alone returns nl / ro / pl for these
    for t in ["delivers, whenever u need", "superb service", "nice good", "very nice payment app", "fast delivery thx"]:
        assert lang(t) == "en", t


def test_long_ascii_non_english_still_detected():
    assert lang("El servicio fue muy malo y la comida llego fria despues de una hora de espera") == "es"
