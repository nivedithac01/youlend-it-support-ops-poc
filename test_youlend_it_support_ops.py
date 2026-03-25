"""
Tests for the YouLend IT Support Operations Dashboard.

Run with:  pytest test_youlend_it_support_ops.py -v
"""

import argparse
import pytest

from youlend_it_support_ops import (
    build_parser,
    cmd_assets,
    cmd_kb,
    cmd_m365,
    cmd_onboarding,
    cmd_tickets,
    load_csv,
)


# ---------------------------------------------------------------------------
# Data loading tests
# ---------------------------------------------------------------------------
class TestDataLoading:
    def test_load_tickets_csv(self):
        tickets = load_csv("tickets.csv")
        assert len(tickets) == 20
        assert "ticket_id" in tickets[0]
        assert "priority" in tickets[0]
        assert "sla_hours" in tickets[0]

    def test_load_assets_csv(self):
        assets = load_csv("assets.csv")
        assert len(assets) == 15
        assert "asset_id" in assets[0]
        assert "warranty_end" in assets[0]

    def test_load_onboarding_csv(self):
        tasks = load_csv("onboarding.csv")
        assert len(tasks) == 10
        assert "type" in tasks[0]
        assert tasks[0]["type"] in ("Onboarding", "Offboarding")


# ---------------------------------------------------------------------------
# Command output tests
# ---------------------------------------------------------------------------
class TestTickets:
    def test_tickets_returns_data(self, capsys):
        args = argparse.Namespace(sla_risk=False)
        result = cmd_tickets(args)
        assert len(result) == 20

    def test_tickets_sla_risk_flag(self, capsys):
        args = argparse.Namespace(sla_risk=True)
        cmd_tickets(args)
        captured = capsys.readouterr()
        assert "SLA Breach Risk" in captured.out

    def test_tickets_priority_distribution(self, capsys):
        args = argparse.Namespace(sla_risk=False)
        cmd_tickets(args)
        captured = capsys.readouterr()
        assert "Priority Distribution" in captured.out
        assert "Critical" in captured.out
        assert "High" in captured.out


class TestOnboarding:
    def test_onboarding_all(self, capsys):
        args = argparse.Namespace(type=None)
        result = cmd_onboarding(args)
        assert len(result) == 10

    def test_onboarding_filter(self, capsys):
        args = argparse.Namespace(type="onboarding")
        result = cmd_onboarding(args)
        assert all(t["type"] == "Onboarding" for t in result)

    def test_offboarding_filter(self, capsys):
        args = argparse.Namespace(type="offboarding")
        result = cmd_onboarding(args)
        assert all(t["type"] == "Offboarding" for t in result)


class TestAssets:
    def test_assets_returns_data(self, capsys):
        args = argparse.Namespace(warranty_alert=False)
        result = cmd_assets(args)
        assert len(result) == 15

    def test_assets_warranty_alert_flag(self, capsys):
        args = argparse.Namespace(warranty_alert=True)
        cmd_assets(args)
        captured = capsys.readouterr()
        assert "Warranty Alerts" in captured.out


class TestM365:
    def test_m365_output(self, capsys):
        args = argparse.Namespace()
        result = cmd_m365(args)
        captured = capsys.readouterr()
        assert "Licence Usage" in captured.out
        assert "Device Compliance" in captured.out
        assert "AV Room Readiness" in captured.out
        assert result["total_licenses"] == 120


class TestKB:
    def test_kb_output(self, capsys):
        args = argparse.Namespace()
        result = cmd_kb(args)
        captured = capsys.readouterr()
        assert "KNOWLEDGE BASE STATS" in captured.out
        assert "Self-Service Resolution Rate" in captured.out
        assert result["total_articles"] == 87


# ---------------------------------------------------------------------------
# CLI parser tests
# ---------------------------------------------------------------------------
class TestParser:
    def test_parser_tickets_command(self):
        parser = build_parser()
        args = parser.parse_args(["tickets", "--sla-risk"])
        assert args.command == "tickets"
        assert args.sla_risk is True

    def test_parser_assets_warranty(self):
        parser = build_parser()
        args = parser.parse_args(["assets", "--warranty-alert"])
        assert args.command == "assets"
        assert args.warranty_alert is True

    def test_parser_onboarding_type(self):
        parser = build_parser()
        args = parser.parse_args(["onboarding", "--type", "offboarding"])
        assert args.command == "onboarding"
        assert args.type == "offboarding"

    def test_parser_no_command(self):
        parser = build_parser()
        args = parser.parse_args([])
        assert args.command is None
