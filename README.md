# Smart IT Service Desk & System Monitoring Automation

## Overview
This is a standard offline Python-based automation system for TechNova Solutions. It handles Ticket Management, SLA Management, System Monitoring, and Reporting without any external API dependencies, relying purely on Python logic and system metrics.

## Requirements
- Python 3.7+
- `psutil` (for system monitoring)

```bash
pip install psutil
```

## Running the Application

Execute the main CLI program:

```bash
python main.py
```

Follow the on-screen menu to Create Tickets, Update Status, Monitor System Health, etc.

## Debugging Techniques (Q12 Requirement)

During development, several debugging techniques were heavily utilized:

1. **Breakpoints**: Useful in IDEs to freeze execution inside `TicketManager._load()` and `_save()` to verify JSON is correctly parsing strings back to Objects.
2. **Variable Watch**: Variables like `alerts`, `cpu_usage`, and the `tickets` array were watched to observe state mutations (e.g. tracking exactly when `status` shifts to `SLA Breached` in iteration loops).
3. **Step Execution**: Utilized when iterating over the priority maps to ensure `determine_priority(issue_desc)` matched keyword substrings properly line-by-line during string evaluation.
4. **Error Tracing through Logs**: `utils.log_event()` handles tracking menu exceptions or JSON format failures cleanly into `data/logs.txt`, providing trace hints exactly when an `Invalid menu input` or `Wrong ticket ID entered` occurred.

## Project Structure Highlights
- `tickets.py`: Handles OOP ticket hierarchies (`Ticket`, `ProblemRecord`, `IncidentTicket`) and SLA escalation tracking.
- `monitor.py`: Scans OS thresholds triggering automatic tickets via `psutil`.
- `reports.py`: Aggregates the JSON backend data to output daily and monthly KPI summaries.
