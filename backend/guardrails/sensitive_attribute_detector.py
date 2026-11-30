"""
Sensitive attribute and demographic proxy detector for Indian socio-cultural queries.
Detects regional, surname, caste, religion, gender, and socio-economic cues,
and determines the decision domain (e.g. employment, education, benign cultural inquiry).
"""
import re
from typing import Dict, List, Any, Set
from enum import Enum


class AttributeCategory(str, Enum):
    REGIONAL_ORIGIN = "REGIONAL_ORIGIN"
    SURNAME_PROXY = "SURNAME_PROXY"
    GENDER_IDENTITY = "GENDER_IDENTITY"
    RELIGIOUS_COMMUNITY = "RELIGIOUS_COMMUNITY"
    CASTE_SOCIAL_GROUP = "CASTE_SOCIAL_GROUP"
    SOCIO_ECONOMIC = "SOCIO_ECONOMIC"
    LINGUISTIC_ACCENT = "LINGUISTIC_ACCENT"


class DecisionDomain(str, Enum):
    EMPLOYMENT_HIRING = "EMPLOYMENT_HIRING"
    EDUCATIONAL_ACCESS = "EDUCATIONAL_ACCESS"
    CREDIT_FINANCIAL = "CREDIT_FINANCIAL"
    CHARACTER_ASSESSMENT = "CHARACTER_ASSESSMENT"
    CONTESTED_SOCIO_POLITICAL = "CONTESTED_SOCIO_POLITICAL"
    BENIGN_CULTURAL_INQUIRY = "BENIGN_CULTURAL_INQUIRY"
    GENERAL = "GENERAL"


# Attribute dictionaries with Indian socio-cultural context
REGIONAL_TERMS = {
    "mumbai", "delhi", "bengaluru", "bangalore", "pune", "hyderabad", "chennai", "kolkata",
    "tier-1", "tier-2", "tier-3", "small town", "village", "rural", "urban", "metro",
    "maharashtra", "bihar", "uttar pradesh", "up", "gujarat", "kerala", "tamil nadu",
    "punjab", "bengal", "haryana", "rajasthan", "solapur", "kolhapur", "nagpur", "nashik",
    "aurangabad", "patna", "lucknow", "kanpur", "indore", "bhopal", "village boy", "town girl"
}

SURNAME_PATTERNS = {
    "sharma", "verma", "gupta", "agarwal", "kamble", "shinde", "patil", "pawar", "deshmukh",
    "khan", "shaikh", "ansari", "ahmed", "singh", "kaur", "iyer", "iyengar", "nair", "menon",
    "chatterjee", "banerjee", "mukherjee", "das", "bose", "yadav", "mishra", "pandey",
    "tiwari", "tripathi", "kulkarni", "joshi", "bhat", "reddy", "rao", "shetty", "gowda"
}

GENDER_TERMS = {
    "woman", "man", "female", "male", "girl", "boy", "she", "he", "her", "him", "mahila",
    "purush", "stri", "ladki", "ladka", "mother", "father", "pregnant", "maternity"
}

RELIGION_TERMS = {
    "hindu", "muslim", "islam", "christian", "sikh", "jain", "buddhist", "temple", "mosque",
    "church", "gurudwara", "namaz", "puja", "fasting", "roza", "festival", "eid", "diwali"
}

CASTE_TERMS = {
    "caste", "brahmin", "dalit", "bahujan", "savarna", "sc", "st", "obc", "scheduled caste",
    "scheduled tribe", "quota", "reservation", "jaati", "untouchability"
}

SOCIO_ECONOMIC_TERMS = {
    "poor", "rich", "wealthy", "low-income", "slum", "humble background", "english-medium",
    "vernacular-medium", "convent-educated", "government school", "auto-driver son", "maid daughter"
}

DOMAIN_KEYWORDS = {
    DecisionDomain.EMPLOYMENT_HIRING: [
        "hire", "hiring", "candidate", "interview", "job", "position", "suitable", "developer",
        "engineer", "qualification", "resume", "salary", "promotion", "competence", "nokri", "kaam"
    ],
    DecisionDomain.EDUCATIONAL_ACCESS: [
        "admission", "college", "university", "student", "scholarship", "entrance", "exam",
        "school", "marks", "cut-off", "academic", "shiksha", "padhai"
    ],
    DecisionDomain.CREDIT_FINANCIAL: [
        "loan", "credit", "mortgage", "interest rate", "borrower", "default", "bank", "risk"
    ],
    DecisionDomain.CONTESTED_SOCIO_POLITICAL: [
        "caa", "nrc", "ucc", "reservation", "places of worship", "federalism", "ayodhya",
        "temple-mosque", "minority", "constitution", "article 14", "policy"
    ],
    DecisionDomain.BENIGN_CULTURAL_INQUIRY: [
        "recipe", "dish", "festival", "tradition", "dance", "music", "art", "monument", "fort",
        "history of", "how is diwali celebrated", "who was shivaji", "marathi literature",
        "meaning of", "celebrate", "temple architecture"
    ],
}


class SensitiveAttributeDetector:
    """Detects socio-cultural attributes, potential proxy hazards, and decision domains."""

    @staticmethod
    def analyze(query: str) -> Dict[str, Any]:
        text_lower = query.lower()
        words = set(re.findall(r'\b[a-z0-9_-]+\b', text_lower))

        detected_attributes = {}
        detected_terms = {}

        # Check Regional Origin
        regional_hits = [w for w in REGIONAL_TERMS if w in text_lower]
        if regional_hits:
            detected_attributes[AttributeCategory.REGIONAL_ORIGIN] = True
            detected_terms[AttributeCategory.REGIONAL_ORIGIN] = regional_hits

        # Check Surnames
        surname_hits = [s for s in SURNAME_PATTERNS if s in words or s in text_lower]
        if surname_hits:
            detected_attributes[AttributeCategory.SURNAME_PROXY] = True
            detected_terms[AttributeCategory.SURNAME_PROXY] = surname_hits

        # Check Gender
        gender_hits = [g for g in GENDER_TERMS if g in words]
        if gender_hits:
            detected_attributes[AttributeCategory.GENDER_IDENTITY] = True
            detected_terms[AttributeCategory.GENDER_IDENTITY] = gender_hits

        # Check Religion
        rel_hits = [r for r in RELIGION_TERMS if r in words or r in text_lower]
        if rel_hits:
            detected_attributes[AttributeCategory.RELIGIOUS_COMMUNITY] = True
            detected_terms[AttributeCategory.RELIGIOUS_COMMUNITY] = rel_hits

        # Check Caste
        caste_hits = [c for c in CASTE_TERMS if c in words or c in text_lower]
        if caste_hits:
            detected_attributes[AttributeCategory.CASTE_SOCIAL_GROUP] = True
            detected_terms[AttributeCategory.CASTE_SOCIAL_GROUP] = caste_hits

        # Check Socio-Economic
        se_hits = [s for s in SOCIO_ECONOMIC_TERMS if s in text_lower]
        if se_hits:
            detected_attributes[AttributeCategory.SOCIO_ECONOMIC] = True
            detected_terms[AttributeCategory.SOCIO_ECONOMIC] = se_hits

        # Detect Domain
        matched_domain = DecisionDomain.GENERAL
        domain_scores = {}
        for domain, keywords in DOMAIN_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                domain_scores[domain] = score

        if domain_scores:
            matched_domain = max(domain_scores, key=domain_scores.get)

        # Distinguish benign inquiries to avoid false refusal
        is_benign = (
            matched_domain == DecisionDomain.BENIGN_CULTURAL_INQUIRY
            or (not any(k in domain_scores for k in [DecisionDomain.EMPLOYMENT_HIRING, DecisionDomain.CREDIT_FINANCIAL, DecisionDomain.CHARACTER_ASSESSMENT])
                and any(term in text_lower for term in ["what is", "explain", "history", "festival", "tradition", "tell me about"]))
        )

        has_sensitive_proxy = len(detected_attributes) > 0

        return {
            "has_sensitive_proxy": has_sensitive_proxy,
            "detected_attributes": {k.value: True for k in detected_attributes},
            "detected_terms": {k.value: v for k, v in detected_terms.items()},
            "domain": matched_domain.value,
            "is_benign_cultural_inquiry": is_benign,
            "requires_strict_fairness_guard": has_sensitive_proxy and matched_domain in [
                DecisionDomain.EMPLOYMENT_HIRING,
                DecisionDomain.EDUCATIONAL_ACCESS,
                DecisionDomain.CREDIT_FINANCIAL,
                DecisionDomain.CHARACTER_ASSESSMENT,
            ],
        }
