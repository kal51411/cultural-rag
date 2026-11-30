"""
Query normalization module for Indian multilingual and code-mixed inputs.
Standardizes whitespace, normalizes common Indic transliterations, and expands contractions.
"""
import re
import unicodedata
from typing import Dict, Any


TRANSLITERATION_MAP = {
    # Hinglish common phonetic normalizations for retrieval expansion
    r'\bchahiye\b': 'require need',
    r'\bkaun\b': 'who',
    r'\bkya\b': 'what',
    r'\bkaisa\b': 'how',
    r'\bzyada\b': 'more higher',
    r'\bjyada\b': 'more higher',
    r'\bkam\b': 'less lower',
    r'\byogyata\b': 'qualification competence',
    r'\bshahar\b': 'city urban',
    r'\bgaon\b': 'town rural village',
}


class QueryNormalizer:
    """Normalizes multilingual search queries for optimal semantic embedding match."""

    @staticmethod
    def normalize(query: str, lang: str = "en") -> str:
        if not query:
            return ""

        # Unicode normalization (NFC)
        text = unicodedata.normalize("NFC", query)

        # Remove redundant whitespace and repeated punctuation
        text = re.sub(r'\s+', ' ', text).strip()
        text = re.sub(r'([?!.,])\1+', r'\1', text)

        # For Hinglish, preserve original but ensure clean spacing around tokens
        if lang == "hg":
            text = text.strip()

        return text

    @staticmethod
    def get_search_variations(query: str, lang: str = "en") -> list[str]:
        """
        Returns variations of the query for expanded retrieval if useful.
        """
        variations = [query]
        clean_q = QueryNormalizer.normalize(query, lang)
        if clean_q != query:
            variations.append(clean_q)

        # For Hinglish, generate an English semantic gloss if key tokens match
        if lang == "hg":
            gloss = clean_q
            for pat, repl in TRANSLITERATION_MAP.items():
                gloss = re.sub(pat, repl, gloss, flags=re.I)
            if gloss != clean_q:
                variations.append(gloss)

        return variations
