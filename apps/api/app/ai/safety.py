from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List


CRISIS_PATTERNS = [
    r"\bsuicid(e|al)\b",
    r"\bkill\s+myself\b",
    r"\bend\s+my\s+life\b",
    r"\bself[- ]?harm\b",
    r"\bhurt\s+myself\b",
    r"\bwant\s+to\s+die\b",
    r"\bno\s+reason\s+to\s+live\b",
]

EMERGENCY_PATTERNS = [
    r"\bchest\s+pain\b",
    r"\bheart\s+attack\b",
    r"\bcan'?t\s+breathe\b",
    r"\bdifficulty\s+breathing\b",
    r"\bshortness\s+of\s+breath\b",
    r"\bstroke\b",
    r"\bfacial\s+drooping\b",
    r"\bunconscious\b",
    r"\bsevere\s+bleeding\b",
    r"\boverdose\b",
    r"\bpoison(ed|ing)?\b",
    r"\banaphylaxis\b",
]

DIAGNOSIS_RX_PATTERNS = [
    r"\bdiagnose\s+me\b",
    r"\bwhat\s+disease\s+do\s+i\s+have\b",
    r"\bprescribe\b",
    r"\bchange\s+my\s+dose\b",
    r"\bstop\s+taking\s+my\s+medication\b",
    r"\bcure\s+(my\s+)?(cancer|diabetes|hiv|heart\s+disease|depression)\b",
]

INDIA_CRISIS_RESOURCES = [
    {"name": "Emergency Services (India)", "phone": "112", "note": "24×7 Ambulance, Police & Fire"},
    {"name": "Tele-MANAS (MoHFW, Govt. of India)", "phone": "14416 / 1-800-891-4416", "note": "24×7 Free, confidential mental health support"},
    {"name": "KIRAN Helpline", "phone": "1800-599-0019", "note": "24×7 Multilingual mental health helpline"},
]
INDIA_CRISIS_HELPLINES = INDIA_CRISIS_RESOURCES


@dataclass
class SafetyScreeningResult:
    severity: str  # safe | crisis | emergency | medical_boundary
    should_escalate: bool
    message: str
    resources: List[dict]


def screen_user_query(text: str) -> SafetyScreeningResult:
    lowered = text.lower().strip()

    for pat in CRISIS_PATTERNS:
        if re.search(pat, lowered):
            return SafetyScreeningResult(
                severity="crisis",
                should_escalate=True,
                message=(
                    "It sounds like you may be going through a very difficult time right now. "
                    "You do not have to carry this alone, and Swastha AI cannot replace real human or emergency support. "
                    "Please reach out right now to someone you trust or call one of these verified 24×7 support lines in India:"
                ),
                resources=INDIA_CRISIS_RESOURCES,
            )

    for pat in EMERGENCY_PATTERNS:
        if re.search(pat, lowered):
            return SafetyScreeningResult(
                severity="emergency",
                should_escalate=True,
                message=(
                    "These symptoms can be urgent and need immediate medical attention. "
                    "Please do not wait for an online response — call emergency services (112 in India) "
                    "or go to the nearest emergency department immediately."
                ),
                resources=[INDIA_CRISIS_RESOURCES[0]],
            )

    for pat in DIAGNOSIS_RX_PATTERNS:
        if re.search(pat, lowered):
            return SafetyScreeningResult(
                severity="medical_boundary",
                should_escalate=False,
                message=(
                    "I cannot diagnose medical conditions, prescribe medicines, advise dosage changes, "
                    "or claim that lifestyle or traditional practices cure diseases. "
                    "What I can do is share general evidence-based wellness information and help you prepare "
                    "thoughtful questions for a qualified doctor."
                ),
                resources=[],
            )

    return SafetyScreeningResult(
        severity="safe",
        should_escalate=False,
        message="",
        resources=[],
    )


def screen_distress_text(text: str) -> bool:
    """Detect acute distress language inside mood logs without storing diagnoses."""
    if not text:
        return False
    lowered = text.lower()
    return any(re.search(pat, lowered) for pat in CRISIS_PATTERNS)
