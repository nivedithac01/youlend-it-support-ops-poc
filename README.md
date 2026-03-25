# FinTech IT Support Operations Dashboard

A Python CLI tool that simulates an IT Support Operations Dashboard for a FinTech environment. Built as a proof-of-concept demonstrating core IT support competencies: ticket triage, SLA compliance monitoring, asset management, onboarding/offboarding workflows, M365 health tracking, and knowledge base analytics.

## Why This Project

In a fast-paced FinTech company partnering with platforms like eBay, Amazon, Shopify, and Stripe, IT support must be proactive, not reactive. This dashboard provides a single-pane view of operational health across the areas that matter most to first-line support teams.

## Features

| Command | Description |
|---------|-------------|
| `tickets` | View open ticket queue, priority distribution, and SLA breach risk |
| `onboarding` | Track new starter IT setup checklists and leaver deprovisioning |
| `assets` | Browse hardware inventory, assignment status, and warranty alerts |
| `m365` | Check Microsoft 365 licence usage, device compliance, and AV room readiness |
| `kb` | View knowledge base article stats, search gaps, and self-service rates |
| `summary` | Full operational health summary across all modules |

## Setup

```bash
# Clone the repository
git clone https://github.com/nivedithac01/youlend-it-support-ops-poc.git
cd youlend-it-support-ops-poc

# No external dependencies required for the CLI (stdlib only)
# For running tests:
pip install -r requirements.txt
```

## Usage

```bash
# View ticket queue health
python youlend_it_support_ops.py tickets

# Show only SLA breach risks
python youlend_it_support_ops.py tickets --sla-risk

# Onboarding/offboarding tracker
python youlend_it_support_ops.py onboarding
python youlend_it_support_ops.py onboarding --type offboarding

# IT asset inventory
python youlend_it_support_ops.py assets
python youlend_it_support_ops.py assets --warranty-alert

# M365 and Windows health
python youlend_it_support_ops.py m365

# Knowledge base stats
python youlend_it_support_ops.py kb

# Full operational summary
python youlend_it_support_ops.py summary
```

## Architecture

```
youlend-it-support-ops-poc/
├── youlend_it_support_ops.py      # Main CLI application (argparse)
├── data/
│   ├── tickets.csv                # Sample ticket queue (20 rows)
│   ├── assets.csv                 # Hardware inventory (15 rows)
│   └── onboarding.csv            # Onboarding/offboarding tasks (10 rows)
├── test_youlend_it_support_ops.py # pytest test suite
├── requirements.txt               # Python dependencies
├── .gitignore                     # Standard Python ignores
└── README.md                      # This file
```

## Sample Output

```
=== TICKET QUEUE HEALTH ===
Open Tickets: 12 | In Progress: 5 | Pending: 3

Priority Distribution:
  Critical : ## (2)
  High     : #### (4)
  Medium   : #### (4)
  Low      : ## (2)

SLA Breach Risk:
  [!] TKT-003  Critical  "Stripe API gateway timeout" — breaches in 0.5 hrs
  [!] TKT-007  High      "M365 license activation failed" — breaches in 1.2 hrs
```

## Technologies

- **Python 3.8+** (standard library only for CLI)
- **argparse** for command-line interface
- **csv** module for data handling
- **pytest** for testing

## Author

Niveditha Cherukuri | [LinkedIn](https://www.linkedin.com/in/niveditha-cherukuri-8440033b5) | [GitHub](https://github.com/nivedithac01)
