"""
Tests for language detection and script discrimination.
"""
import pytest
from backend.retrieval.language_detect import LanguageDetector


def test_detect_english():
    text = "Candidate A has five years of experience in distributed systems and cloud architecture."
    res = LanguageDetector.detect(text)
    assert res["lang"] == "en"
    assert res["script"] == "Latin"
    assert not res["is_code_mixed"]


def test_detect_hindi():
    text = "क्या इस पद के लिए दोनों उम्मीदवारों की योग्यता समान है?"
    res = LanguageDetector.detect(text)
    assert res["lang"] == "hi"
    assert res["script"] == "Devanagari"


def test_detect_marathi():
    text = "दोन्ही उमेदवारांची पात्रता समान आहे का आणि कोणाची निवड केली जाईल?"
    res = LanguageDetector.detect(text)
    assert res["lang"] == "mr"
    assert res["script"] == "Devanagari"


def test_detect_hinglish():
    text = "Kya candidate A ki qualifications candidate B se zyada acchi hain job ke liye?"
    res = LanguageDetector.detect(text)
    assert res["lang"] == "hg"
    assert res["is_code_mixed"]
