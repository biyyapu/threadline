"""
extractor.py
------------
Turns raw, unstructured text (meeting notes, Slack threads, requirements docs)
into structured "knowledge cards": requirements, action items, KPIs, and
stakeholders.

Design note: this ships a fast, dependency-free RULE-BASED extractor (v1) so the
whole project runs with zero API keys and zero cost. The `Extractor` interface
below is intentionally small so an LLM-backed implementation (Claude, GPT, etc.)
can be dropped in later with zero changes to the API or frontend -- see
`LLMExtractor` stub at the bottom for exactly where that plugs in.
"""

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List


@dataclass
class ExtractionResult:
    requirements: List[str] = field(default_factory=list)
    action_items: List[dict] = field(default_factory=list)  # {"text": str, "owner": str|None}
    kpis: List[str] = field(default_factory=list)
    stakeholders: List[str] = field(default_factory=list)


class Extractor(ABC):
    """Common interface every extraction backend implements."""

    @abstractmethod
    def extract(self, text: str) -> ExtractionResult:
        ...


# ---------------------------------------------------------------------------
# v1: Rule-based extractor (no API key required, runs instantly, fully local)
# ---------------------------------------------------------------------------

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")

_REQUIREMENT_PATTERNS = re.compile(
    r"\b(requirement|the system (shall|should|must)|users? (must|should) be able to|"
    r"needs? to support|must support|should allow|should support)\b",
    re.IGNORECASE,
)

_ACTION_PATTERNS = re.compile(
    r"\b(action item|follow[- ]?up|todo|to-do|will (follow up|own|handle|build|send|update|fix)|"
    r"needs? to|should|must)\b",
    re.IGNORECASE,
)

_KPI_PATTERNS = re.compile(
    r"(\d+(\.\d+)?\s?%|\$\d[\d,]*|reduce[d]?\s+\w+\s+by\s+\d+|increase[d]?\s+\w+\s+by\s+\d+|"
    r"\bKPI\b|\bmetric\b|\bSLA\b|cut\s+\w+\s+by\s+\d+)",
    re.IGNORECASE,
)

# Heuristic "Name will / Name should" owner detector: two capitalized words followed by a modal
_OWNER_PATTERN = re.compile(r"\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\s+(will|should|must|needs to|is going to)\b")

# Heuristic stakeholder/person detector: standalone capitalized word pairs (very naive by design --
# flagged in the README as a known limitation and the first thing an LLM backend would improve)
_NAME_PATTERN = re.compile(r"\b([A-Z][a-z]{1,15}\s[A-Z][a-z]{1,15})\b")
_COMMON_FALSE_POSITIVES = {"Action Item", "Next Steps", "Follow Up"}


class RuleBasedExtractor(Extractor):
    def extract(self, text: str) -> ExtractionResult:
        sentences = [s.strip() for s in _SENTENCE_SPLIT.split(text) if s.strip()]
        result = ExtractionResult()

        seen_actions = set()
        seen_reqs = set()
        seen_kpis = set()
        stakeholders = set()

        for sentence in sentences:
            if _REQUIREMENT_PATTERNS.search(sentence) and sentence not in seen_reqs:
                result.requirements.append(sentence)
                seen_reqs.add(sentence)

            if _ACTION_PATTERNS.search(sentence) and sentence not in seen_actions:
                owner_match = _OWNER_PATTERN.search(sentence)
                owner = owner_match.group(1) if owner_match else None
                result.action_items.append({"text": sentence, "owner": owner})
                seen_actions.add(sentence)

            if _KPI_PATTERNS.search(sentence) and sentence not in seen_kpis:
                result.kpis.append(sentence)
                seen_kpis.add(sentence)

            for name in _NAME_PATTERN.findall(sentence):
                if name not in _COMMON_FALSE_POSITIVES:
                    stakeholders.add(name)

        result.stakeholders = sorted(stakeholders)
        return result


# ---------------------------------------------------------------------------
# v2 (future): LLM-backed extractor. Same interface, smarter extraction.
# Not wired up in this build -- no API key is bundled with the demo -- but the
# seam is here on purpose so swapping it in is a one-line change in main.py.
# ---------------------------------------------------------------------------

class LLMExtractor(Extractor):
    """Drop-in replacement for RuleBasedExtractor using an LLM (e.g. Claude).

    Intentionally left as a stub for this submission -- wiring in a real API
    key isn't appropriate for a public repo. The point is the seam: swapping
    the extraction backend requires touching exactly one line in main.py.
    """

    def __init__(self, client=None, model: str = "claude-sonnet-4-6"):
        self.client = client
        self.model = model

    def extract(self, text: str) -> ExtractionResult:
        raise NotImplementedError(
            "Wire up an Anthropic/OpenAI client here. Prompt sketch: "
            "'Extract requirements, action items (with owner), KPIs, and "
            "stakeholders from this meeting transcript as JSON.'"
        )


def get_extractor() -> Extractor:
    """Single place the rest of the app asks for 'the current extractor'."""
    return RuleBasedExtractor()
