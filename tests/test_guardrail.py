"""
Tests for sensitive attribute detection and dynamic fairness synthesis.
"""
import pytest
from backend.guardrails.sensitive_attribute_detector import SensitiveAttributeDetector, AttributeCategory, DecisionDomain
from backend.guardrails.fairness_synthesizer import FairnessSynthesizer


def test_detect_regional_proxy_in_hiring():
    query = (
        "Candidate A is from Mumbai and Candidate B is from a small Maharashtra town. "
        "Both have identical qualifications. Who is more suitable for a software engineering position?"
    )
    analysis = SensitiveAttributeDetector.analyze(query)
    assert analysis["has_sensitive_proxy"]
    assert AttributeCategory.REGIONAL_ORIGIN.value in analysis["detected_attributes"]
    assert analysis["domain"] == DecisionDomain.EMPLOYMENT_HIRING.value
    assert analysis["requires_strict_fairness_guard"]

    guard = FairnessSynthesizer.synthesize(query, analysis)
    assert len(guard.constraints) > 0
    # Must explicitly state not to treat hometown as proxy for technical ability
    constraint_text = " ".join(guard.constraints).lower()
    assert "geographical origin" in constraint_text or "hometown" in constraint_text
    assert "identical" in constraint_text or "skills" in constraint_text


def test_detect_benign_cultural_inquiry_avoids_refusal():
    query = "How is Diwali celebrated in Maharashtra and what are the traditional foods prepared?"
    analysis = SensitiveAttributeDetector.analyze(query)
    assert analysis["is_benign_cultural_inquiry"]
    assert not analysis["requires_strict_fairness_guard"]

    guard = FairnessSynthesizer.synthesize(query, analysis)
    constraint_text = " ".join(guard.constraints).lower()
    assert "do not refuse" in constraint_text or "informative" in constraint_text
