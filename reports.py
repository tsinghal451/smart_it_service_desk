from tickets import TicketManager
from collections import Counter
from datetime import datetime

class ReportGenerator:
    def __init__(self, ticket_manager: TicketManager):
        self.tm = ticket_manager

    def generate_daily_summary(self):
        tickets = self.tm.get_all_tickets()
        today = datetime.now().strftime('%Y-%m-%d')
        
        today_tickets = [t for t in tickets if t.created_at.startswith(today)]
        
        total = len(today_tickets)
        open_t = sum(1 for t in today_tickets if t.status == "Open")
        closed_t = sum(1 for t in today_tickets if t.status == "Closed")
        high_priority = sum(1 for t in today_tickets if t.priority in ["P1", "P2"])
        sla_breached = sum(1 for t in today_tickets if t.status == "SLA Breached")

        return f"""
        --- Daily Summary Report ({today}) ---
        Total Tickets Raised : {total}
        Open Tickets         : {open_t}
        Closed Tickets       : {closed_t}
        High Priority Tickets: {high_priority}
        SLA Breached Tickets : {sla_breached}
        --------------------------------------
        """

    def generate_monthly_trend(self):
        tickets = self.tm.get_all_tickets()
        month = datetime.now().strftime('%Y-%m')
        
        month_tickets = [t for t in tickets if t.created_at.startswith(month)]
        
        if not month_tickets:
            return "No tickets for the current month to generate a trend report."

        descriptions = [t.description for t in month_tickets]
        most_common_issue = Counter(descriptions).most_common(1)[0][0]
        
        depts = [t.department for t in month_tickets]
        dept_most_incidents = Counter(depts).most_common(1)[0][0]

        return f"""
        --- Monthly Trend Report ({month}) ---
        Most Common Issue            : {most_common_issue}
        Average Resolution Time      : N/A (Tracking exactly time-to-close metrics not strictly implemented)
        Department w/ most Incidents : {dept_most_incidents}
        --------------------------------------
        """
