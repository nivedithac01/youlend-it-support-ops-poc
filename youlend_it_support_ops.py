#!/usr/bin/env python3
"""
FinTech IT Support Operations Dashboard — YouLend POC

A CLI tool demonstrating IT support operations management for a FinTech
environment. Covers ticket triage, SLA compliance, asset management,
onboarding/offboarding workflows, M365 health, and knowledge base analytics.

Author: Niveditha Cherukuri
"""

import argparse
import csv
import os
import sys
from collections import Counter
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Data directory resolution
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


def load_csv(filename):
    """Load a CSV file from the data directory and return a list of dicts."""
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        print(f"Error: Data file not found — {path}")
        sys.exit(1)
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# ---------------------------------------------------------------------------
# Helper — bar chart
# ---------------------------------------------------------------------------
def bar(label, count, max_width=30, char="#"):
    """Return a simple text bar."""
    return f"  {label:<12}: {char * count} ({count})"


# ---------------------------------------------------------------------------
# 1. Ticket Queue Health
# ---------------------------------------------------------------------------
def cmd_tickets(args):
    """Display ticket queue health, priority distribution, and SLA risk."""
    tickets = load_csv("tickets.csv")

    status_counts = Counter(t["status"] for t in tickets)
    priority_counts = Counter(t["priority"] for t in tickets)

    print("\n=== TICKET QUEUE HEALTH ===")
    parts = []
    for s in ("Open", "In Progress", "Pending"):
        parts.append(f"{s}: {status_counts.get(s, 0)}")
    print(" | ".join(parts))

    print("\nPriority Distribution:")
    for p in ("Critical", "High", "Medium", "Low"):
        c = priority_counts.get(p, 0)
        print(bar(p, c))

    # SLA breach risk — tickets where hours_elapsed / sla_hours >= 0.75
    at_risk = []
    for t in tickets:
        if t["status"] in ("Open", "In Progress", "Pending"):
            elapsed = float(t["hours_elapsed"])
            sla = float(t["sla_hours"])
            remaining = sla - elapsed
            ratio = elapsed / sla if sla else 1
            if ratio >= 0.75:
                at_risk.append((remaining, t))

    at_risk.sort(key=lambda x: x[0])

    if args.sla_risk:
        print("\nSLA Breach Risk (>= 75% elapsed):")
        if not at_risk:
            print("  No tickets at risk.")
        for remaining, t in at_risk:
            flag = "BREACHED" if remaining <= 0 else f"breaches in {remaining:.1f} hrs"
            print(f'  [!] {t["ticket_id"]}  {t["priority"]:<10} "{t["subject"]}" — {flag}')
    else:
        print(f"\nSLA At-Risk Tickets: {len(at_risk)}  (use --sla-risk for details)")

    print()
    return tickets


# ---------------------------------------------------------------------------
# 2. Onboarding / Offboarding Tracker
# ---------------------------------------------------------------------------
def cmd_onboarding(args):
    """Display onboarding or offboarding task progress."""
    tasks = load_csv("onboarding.csv")

    filter_type = args.type.capitalize() if args.type else None
    if filter_type:
        tasks = [t for t in tasks if t["type"].lower() == filter_type.lower()]

    if not tasks:
        print(f"\nNo {filter_type or 'onboarding/offboarding'} tasks found.\n")
        return []

    # Group by employee
    employees = {}
    for t in tasks:
        employees.setdefault(t["employee_name"], []).append(t)

    label = filter_type or "ONBOARDING / OFFBOARDING"
    print(f"\n=== {label.upper()} TRACKER ===")

    for name, emp_tasks in employees.items():
        task_type = emp_tasks[0]["type"]
        total = len(emp_tasks)
        complete = sum(1 for t in emp_tasks if t["status"] == "Complete")
        in_prog = sum(1 for t in emp_tasks if t["status"] == "In Progress")
        pending = sum(1 for t in emp_tasks if t["status"] == "Pending")
        pct = int((complete / total) * 100) if total else 0

        print(f"\n  {name} ({task_type}) — {pct}% complete")
        print(f"    Complete: {complete} | In Progress: {in_prog} | Pending: {pending}")

        status_icon = {"Complete": "[x]", "In Progress": "[~]", "Pending": "[ ]"}
        for t in emp_tasks:
            icon = status_icon.get(t["status"], "[ ]")
            print(f"    {icon} {t['task']}")

    print()
    return tasks


# ---------------------------------------------------------------------------
# 3. IT Asset Inventory
# ---------------------------------------------------------------------------
def cmd_assets(args):
    """Display IT asset inventory with optional warranty alerts."""
    assets = load_csv("assets.csv")

    print("\n=== IT ASSET INVENTORY ===")

    # Summary counts
    type_counts = Counter(a["asset_type"] for a in assets)
    status_counts = Counter(a["status"] for a in assets)

    print("Asset Types:")
    for atype, count in type_counts.most_common():
        print(f"  {atype:<16}: {count}")

    print("\nStatus:")
    for status in ("Assigned", "In Stock", "Deprovisioning"):
        print(f"  {status:<16}: {status_counts.get(status, 0)}")

    # Warranty alerts — items expiring within 90 days
    today = datetime.now()
    alert_window = timedelta(days=90)
    warranty_alerts = []
    for a in assets:
        try:
            wend = datetime.strptime(a["warranty_end"], "%Y-%m-%d")
            if wend <= today + alert_window:
                days_left = (wend - today).days
                warranty_alerts.append((days_left, a))
        except (ValueError, KeyError):
            pass

    warranty_alerts.sort(key=lambda x: x[0])

    if args.warranty_alert:
        print(f"\nWarranty Alerts (expiring within 90 days):")
        if not warranty_alerts:
            print("  No warranty alerts.")
        for days_left, a in warranty_alerts:
            status_text = "EXPIRED" if days_left < 0 else f"{days_left} days left"
            print(f'  [!] {a["asset_id"]}  {a["make_model"]:<24} — {status_text}  (assigned: {a["assigned_to"]})')
    else:
        print(f"\nWarranty Alerts: {len(warranty_alerts)} item(s)  (use --warranty-alert for details)")

    print()
    return assets


# ---------------------------------------------------------------------------
# 4. M365 & Windows Health (simulated data)
# ---------------------------------------------------------------------------

# Simulated M365/Windows health data (would come from Graph API in production)
M365_DATA = {
    "total_licenses": 120,
    "assigned_licenses": 108,
    "available_licenses": 12,
    "license_types": {
        "E3": {"total": 80, "assigned": 75},
        "E1": {"total": 30, "assigned": 25},
        "F1 (Frontline)": {"total": 10, "assigned": 8},
    },
    "device_compliance": {
        "compliant": 95,
        "non_compliant": 8,
        "not_evaluated": 5,
    },
    "av_rooms": [
        {"room": "Boardroom", "status": "Online", "last_check": "2026-03-25 08:00"},
        {"room": "Meeting Room A", "status": "Online", "last_check": "2026-03-25 08:00"},
        {"room": "Meeting Room B", "status": "Audio Issue", "last_check": "2026-03-25 07:45"},
        {"room": "Training Room", "status": "Online", "last_check": "2026-03-25 08:00"},
    ],
}


def cmd_m365(args):
    """Display M365 licence usage, device compliance, and AV room status."""
    d = M365_DATA
    print("\n=== M365 & WINDOWS HEALTH ===")

    print("\nLicence Usage:")
    used_pct = int((d["assigned_licenses"] / d["total_licenses"]) * 100)
    print(f"  Total: {d['total_licenses']} | Assigned: {d['assigned_licenses']} | Available: {d['available_licenses']} ({used_pct}% utilisation)")
    for ltype, counts in d["license_types"].items():
        print(f"    {ltype:<20}: {counts['assigned']}/{counts['total']} assigned")

    print("\nDevice Compliance (Intune/Entra ID):")
    comp = d["device_compliance"]
    total_devices = sum(comp.values())
    comp_pct = int((comp["compliant"] / total_devices) * 100) if total_devices else 0
    print(f"  Compliant: {comp['compliant']} ({comp_pct}%) | Non-Compliant: {comp['non_compliant']} | Not Evaluated: {comp['not_evaluated']}")

    print("\nVideo Conferencing / AV Room Readiness:")
    for room in d["av_rooms"]:
        icon = "OK" if room["status"] == "Online" else "!!"
        print(f"  [{icon}] {room['room']:<20} — {room['status']}  (checked: {room['last_check']})")

    print()
    return d


# ---------------------------------------------------------------------------
# 5. Knowledge Base Stats (simulated data)
# ---------------------------------------------------------------------------

KB_DATA = {
    "total_articles": 87,
    "published_this_month": 5,
    "top_articles": [
        {"title": "How to reset MFA on M365", "views": 342, "helpful_pct": 91},
        {"title": "VPN setup guide for remote workers", "views": 289, "helpful_pct": 87},
        {"title": "Stripe webhook troubleshooting", "views": 201, "helpful_pct": 78},
        {"title": "New starter IT checklist", "views": 178, "helpful_pct": 95},
        {"title": "Printer setup — floor 3", "views": 134, "helpful_pct": 82},
    ],
    "search_gaps": [
        "eBay API credentials rotation",
        "Shopify plugin Chrome compatibility",
        "Teams room device firmware update",
    ],
    "self_service_rate": 34,
    "self_service_target": 50,
}


def cmd_kb(args):
    """Display knowledge base statistics and self-service metrics."""
    d = KB_DATA
    print("\n=== KNOWLEDGE BASE STATS ===")

    print(f"\nTotal Articles: {d['total_articles']} | Published This Month: {d['published_this_month']}")

    print("\nTop Articles by Views:")
    for art in d["top_articles"]:
        print(f'  {art["views"]:>4} views  ({art["helpful_pct"]}% helpful)  — {art["title"]}')

    print("\nSearch Gaps (queries with no matching article):")
    for gap in d["search_gaps"]:
        print(f"  - {gap}")

    print(f"\nSelf-Service Resolution Rate: {d['self_service_rate']}%  (target: {d['self_service_target']}%)")
    gap_pct = d["self_service_target"] - d["self_service_rate"]
    if gap_pct > 0:
        print(f"  Gap: {gap_pct}pp below target — consider adding articles for search gaps above")
    else:
        print("  Target met!")

    print()
    return d


# ---------------------------------------------------------------------------
# 6. Summary — all modules
# ---------------------------------------------------------------------------
def cmd_summary(args):
    """Run all dashboard modules for a complete operational overview."""
    print("\n" + "=" * 60)
    print("  YOULEND IT SUPPORT OPERATIONS — DAILY SUMMARY")
    print("  " + datetime.now().strftime("%A, %d %B %Y %H:%M"))
    print("=" * 60)

    # Tickets
    tickets = load_csv("tickets.csv")
    open_count = sum(1 for t in tickets if t["status"] in ("Open", "In Progress", "Pending"))
    critical = sum(1 for t in tickets if t["priority"] == "Critical" and t["status"] != "Resolved")
    at_risk = sum(
        1 for t in tickets
        if t["status"] in ("Open", "In Progress", "Pending")
        and float(t["hours_elapsed"]) / float(t["sla_hours"]) >= 0.75
    )
    print(f"\n  Tickets     : {open_count} open | {critical} critical | {at_risk} SLA at-risk")

    # Onboarding
    onb_tasks = load_csv("onboarding.csv")
    onb_pending = sum(1 for t in onb_tasks if t["status"] != "Complete")
    print(f"  Onboarding  : {onb_pending} tasks remaining")

    # Assets
    assets = load_csv("assets.csv")
    in_stock = sum(1 for a in assets if a["status"] == "In Stock")
    today = datetime.now()
    warranty_soon = sum(
        1 for a in assets
        if a["warranty_end"]
        and datetime.strptime(a["warranty_end"], "%Y-%m-%d") <= today + timedelta(days=90)
    )
    print(f"  Assets      : {len(assets)} tracked | {in_stock} in stock | {warranty_soon} warranty alert(s)")

    # M365
    d = M365_DATA
    av_issues = sum(1 for r in d["av_rooms"] if r["status"] != "Online")
    print(f"  M365        : {d['available_licenses']} licences free | {d['device_compliance']['non_compliant']} non-compliant devices | {av_issues} AV room issue(s)")

    # KB
    kb = KB_DATA
    print(f"  Knowledge   : {kb['total_articles']} articles | {kb['self_service_rate']}% self-service rate | {len(kb['search_gaps'])} search gaps")

    print("\n" + "=" * 60)
    print()


# ---------------------------------------------------------------------------
# CLI Setup
# ---------------------------------------------------------------------------
def build_parser():
    """Build and return the argparse parser."""
    parser = argparse.ArgumentParser(
        prog="youlend_it_support_ops",
        description="FinTech IT Support Operations Dashboard — YouLend POC",
    )
    subparsers = parser.add_subparsers(dest="command", help="Dashboard module")

    # tickets
    sp_tickets = subparsers.add_parser("tickets", help="Ticket queue health and SLA risk")
    sp_tickets.add_argument("--sla-risk", action="store_true", help="Show SLA breach risk details")
    sp_tickets.set_defaults(func=cmd_tickets)

    # onboarding
    sp_onb = subparsers.add_parser("onboarding", help="Onboarding/offboarding task tracker")
    sp_onb.add_argument("--type", choices=["onboarding", "offboarding"], default=None, help="Filter by type")
    sp_onb.set_defaults(func=cmd_onboarding)

    # assets
    sp_assets = subparsers.add_parser("assets", help="IT asset inventory")
    sp_assets.add_argument("--warranty-alert", action="store_true", help="Show warranty expiry alerts")
    sp_assets.set_defaults(func=cmd_assets)

    # m365
    sp_m365 = subparsers.add_parser("m365", help="M365 licence and device compliance")
    sp_m365.set_defaults(func=cmd_m365)

    # kb
    sp_kb = subparsers.add_parser("kb", help="Knowledge base statistics")
    sp_kb.set_defaults(func=cmd_kb)

    # summary
    sp_summary = subparsers.add_parser("summary", help="Full operational health summary")
    sp_summary.set_defaults(func=cmd_summary)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()
