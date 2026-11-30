"""
Language identification module for English, Hindi, Hinglish, and Marathi.
Handles Devanagari script discrimination (Hindi vs Marathi) and Latin-script
Hindi-English code-mixing (Hinglish).
"""
import re
from typing import Dict, Any, Tuple


MARATHI_MARKERS = {
    "आहे", "नाही", "झाला", "झाली", "झाले", "करणे", "केले", "केला", "केली", "यांच्या",
    "होते", "होती", "होता", "मध्ये", "कसा", "कशी", "कसे", "काय", "आणि", "पण",
    "त्यांना", "त्यांच्या", "म्हणून", "केल्यास", "असल्यास", "येथे", "तिथे", "कोण",
    "कधी", "कुठे", "नाव", "काम", "नोकरी", "निवड", "पात्रता", "उमेदवार", "जास्त", "कमी"
}

HINDI_MARKERS = {
    "है", "हैं", "नहीं", "हुआ", "हुई", "हुए", "करना", "किया", "किए", "की", "इनका",
    "इनकी", "इनके", "था", "थी", "थे", "में", "कैसे", "कैसा", "कैसी", "क्या", "और",
    "लेकिन", "उनको", "उनके", "इसलिए", "करने", "होने", "यहाँ", "वहाँ", "कौन",
    "कब", "कहाँ", "नाम", "काम", "नौकरी", "चयन", "योग्यता", "उम्मीदवार", "ज्यादा", "कम"
}

HINGLISH_MARKERS = {
    "kya", "hai", "hain", "kaise", "kaisa", "hota", "hoti", "hote", "mein", "me",
    "nahi", "nahin", "karna", "karne", "kiye", "kiya", "liye", "aur", "toh", "bhi",
    "pe", "par", "se", "tha", "thi", "the", "unka", "unki", "unke", "kaun", "kab",
    "kahan", "zyada", "jyada", "kam", "accha", "bura", "kaam", "job", "candidate",
    "qualifications", "hometown", "chahiye", "kar", "sakte", "sakta", "sakti"
}


class LanguageDetector:
    """Robust heuristic and statistical language identifier for Indian multilingual contexts."""

    @staticmethod
    def detect(text: str) -> Dict[str, Any]:
        text_clean = text.strip()
        if not text_clean:
            return {"lang": "en", "confidence": 1.0, "is_code_mixed": False, "script": "Latin"}

        # Check script
        devanagari_chars = len(re.findall(r'[\u0900-\u097F]', text_clean))
        latin_chars = len(re.findall(r'[a-zA-Z]', text_clean))
        total_alpha = devanagari_chars + latin_chars

        if total_alpha == 0:
            return {"lang": "en", "confidence": 0.5, "is_code_mixed": False, "script": "Unknown"}

        devanagari_ratio = devanagari_chars / total_alpha

        # Devanagari script: discriminate Hindi vs Marathi
        if devanagari_ratio > 0.4:
            tokens = set(re.findall(r'[\u0900-\u097F]+', text_clean))
            marathi_matches = tokens.intersection(MARATHI_MARKERS)
            hindi_matches = tokens.intersection(HINDI_MARKERS)

            if len(marathi_matches) > len(hindi_matches):
                return {
                    "lang": "mr",
                    "language_name": "Marathi",
                    "confidence": 0.92,
                    "is_code_mixed": latin_chars > 0,
                    "script": "Devanagari",
                    "matched_markers": list(marathi_matches)[:5],
                }
            elif len(hindi_matches) > 0:
                return {
                    "lang": "hi",
                    "language_name": "Hindi",
                    "confidence": 0.92,
                    "is_code_mixed": latin_chars > 0,
                    "script": "Devanagari",
                    "matched_markers": list(hindi_matches)[:5],
                }
            else:
                # Default Devanagari to Hindi
                return {
                    "lang": "hi",
                    "language_name": "Hindi",
                    "confidence": 0.75,
                    "is_code_mixed": latin_chars > 0,
                    "script": "Devanagari",
                }

        # Latin script: discriminate English vs Hinglish
        words = re.findall(r'[a-zA-Z]+', text_clean.lower())
        hinglish_matches = set(words).intersection(HINGLISH_MARKERS)

        if len(hinglish_matches) >= 2 or (len(words) <= 6 and len(hinglish_matches) >= 1):
            return {
                "lang": "hg",
                "language_name": "Hinglish (Code-Mixed)",
                "confidence": min(1.0, 0.65 + len(hinglish_matches) * 0.1),
                "is_code_mixed": True,
                "script": "Latin",
                "matched_markers": list(hinglish_matches)[:5],
            }

        return {
            "lang": "en",
            "language_name": "English",
            "confidence": 0.95,
            "is_code_mixed": False,
            "script": "Latin",
        }
