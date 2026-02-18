"""Tests for Beat Monitor Agent."""

import pytest
from agents.beat_monitor.schemas import AlertRule, RuleType, AlertPriority
from agents.beat_monitor.pipeline import RuleEngine


class TestRuleEngine:
    def test_keyword_match(self):
        engine = RuleEngine()
        rule = AlertRule(
            rule_id="r1", rule_type=RuleType.KEYWORD,
            pattern="corruption", priority=AlertPriority.HIGH,
        )
        assert engine.evaluate(rule, "Report on corruption in city hall") is True

    def test_keyword_no_match(self):
        engine = RuleEngine()
        rule = AlertRule(
            rule_id="r1", rule_type=RuleType.KEYWORD,
            pattern="corruption", priority=AlertPriority.HIGH,
        )
        assert engine.evaluate(rule, "Report on local sports events") is False

    def test_disabled_rule(self):
        engine = RuleEngine()
        rule = AlertRule(
            rule_id="r1", rule_type=RuleType.KEYWORD,
            pattern="corruption", priority=AlertPriority.HIGH,
            enabled=False,
        )
        assert engine.evaluate(rule, "Report on corruption") is False

    def test_regex_match(self):
        engine = RuleEngine()
        rule = AlertRule(
            rule_id="r1", rule_type=RuleType.REGEX,
            pattern=r"\$\d+,\d+", priority=AlertPriority.MEDIUM,
        )
        assert engine.evaluate(rule, "Spent $1,000 on supplies") is True
