import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.extractor import RuleBasedExtractor


def test_extracts_requirement_sentences():
    extractor = RuleBasedExtractor()
    text = "The system must support role-based permissions before launch."
    result = extractor.extract(text)
    assert len(result.requirements) == 1
    assert "role-based permissions" in result.requirements[0]


def test_extracts_action_item_with_owner():
    extractor = RuleBasedExtractor()
    text = "Daniel will own the CSV export work and needs to support it by next sprint."
    result = extractor.extract(text)
    assert len(result.action_items) >= 1
    owners = [a["owner"] for a in result.action_items if a["owner"]]
    assert "Daniel" in owners


def test_extracts_kpi_with_percentage():
    extractor = RuleBasedExtractor()
    text = "We need to reduce response time by at least 35% before launch."
    result = extractor.extract(text)
    assert len(result.kpis) == 1
    assert "35%" in result.kpis[0]


def test_extracts_stakeholder_names():
    extractor = RuleBasedExtractor()
    text = "Sarah Chen will follow up with the Northwind account team by Friday."
    result = extractor.extract(text)
    assert "Sarah Chen" in result.stakeholders


def test_empty_text_returns_empty_result():
    extractor = RuleBasedExtractor()
    result = extractor.extract("")
    assert result.requirements == []
    assert result.action_items == []
    assert result.kpis == []
    assert result.stakeholders == []


def test_no_duplicate_requirements():
    extractor = RuleBasedExtractor()
    text = "The system must support exports. The system must support exports."
    result = extractor.extract(text)
    assert len(result.requirements) == 1
