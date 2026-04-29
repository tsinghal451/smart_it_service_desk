from utils import save_tickets, load_tickets, backup_tickets, PROBLEMS_FILE
from logger import app_logger
from datetime import datetime, timedelta

PRIORITY_MAP = {
    "Server Down": "P1",
    "Internet Down": "P2",
    "Laptop Slow": "P3",
    "Password Reset": "P4"
}

SLA_HOURS = {
    "P1": 1,
    "P2": 4,
    "P3": 8,
    "P4": 24
}

class Ticket:
    def __init__(self, ticket_id, name, department, description, category, priority, status="Open", created_at=None):
        self.ticket_id = ticket_id
        self.name = name
        self.department = department
        self.description = description
        self.category = category
        self.priority = priority
        self.status = status
        self.created_at = created_at if created_at else datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def to_dict(self):
        return {
            "ticket_id": self.ticket_id,
            "name": self.name,
            "department": self.department,
            "description": self.description,
            "category": self.category,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at,
            "type": self.__class__.__name__
        }

    @classmethod
    def from_dict(cls, data):
        t_type = data.pop("type", "Ticket")
        if t_type == "IncidentTicket":
            return IncidentTicket(**data)
        elif t_type == "ServiceRequest":
            return ServiceRequest(**data)
        elif t_type == "ProblemRecord":
            return ProblemRecord(**data)
        elif t_type == "ChangeRecord":
            return ChangeRecord(**data)
        return cls(**data)

class IncidentTicket(Ticket):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class ServiceRequest(Ticket):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class ProblemRecord(Ticket):
    def __init__(self, related_issue="", *args, **kwargs):
        self.related_issue = related_issue
        super().__init__(*args, **kwargs)

    def to_dict(self):
        d = super().to_dict()
        d["related_issue"] = self.related_issue
        return d

class ChangeRecord(Ticket):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
class TicketManager:
    def __init__(self):
        self.tickets = []
        self._load()

    def _load(self):
        raw_data = load_tickets()
        self.tickets = [Ticket.from_dict(d) for d in raw_data]
        # Also load problem records
        problem_data = load_tickets(PROBLEMS_FILE)
        self.tickets.extend([Ticket.from_dict(d) for d in problem_data])

    def _save(self):
        regular_tickets = [t.to_dict() for t in self.tickets if not isinstance(t, ProblemRecord)]
        problem_records = [t.to_dict() for t in self.tickets if isinstance(t, ProblemRecord)]
        
        save_tickets(regular_tickets)
        save_tickets(problem_records, PROBLEMS_FILE)
        backup_tickets(regular_tickets + problem_records)

    def generate_id(self):
        if not self.tickets:
            return "TKT-1001"
        try:
            ids = [int(t.ticket_id.split('-')[1]) for t in self.tickets if t.ticket_id.startswith("TKT-")]
            return f"TKT-{max(ids) + 1 if ids else 1001}"
        except Exception:
            return f"TKT-{len(self.tickets) + 1001}"

    def determine_priority(self, issue_desc):
        """Automatically assign priority based on incident issue description."""
        for key, value in PRIORITY_MAP.items():
            if key.lower() in issue_desc.lower():
                return value
        return "P4" # Default low priority

    def create_ticket(self, name, department, description, category, priority=None):
        if not description.strip():
            raise ValueError("Issue description cannot be empty")
            
        if not priority:
            priority = self.determine_priority(description)
            
        ticket_id = self.generate_id()
        
        # ITIL: Classify based on category or type. Simple logic here.
        if category.lower() in ["service request", "access", "software install"]:
            ticket = ServiceRequest(ticket_id, name, department, description, category, priority)
        else:
            ticket = IncidentTicket(ticket_id, name, department, description, category, priority)
            
        self.tickets.append(ticket)
        self._save()
        app_logger.info(f"Ticket created: {ticket_id} ({priority})")
        
        self.check_problem_record(description)
        return ticket

    def check_problem_record(self, description):
        """ITIL: If the same issue occurs 5 times, create a Problem Record."""
        # Simple match for exact substring or identical generic description
        count = sum(1 for t in self.tickets if t.description.lower() == description.lower() and t.status != "SLA Breached")
        if count >= 5:
            # Create a problem record if one doesn't exist for this issue
            exists = any(isinstance(t, ProblemRecord) and t.related_issue.lower() == description.lower() for t in self.tickets)
            if not exists:
                pr_id = self.generate_id()
                pr = ProblemRecord(
                    related_issue=description,
                    ticket_id=pr_id,
                    name="System Auto-generated",
                    department="IT InfoSec",
                    description=f"Problem Record: Recurring issue '{description}' observed {count} times.",
                    category="Problem Management",
                    priority="P1"
                )
                self.tickets.append(pr)
                self._save()
                app_logger.warning(f"Problem Record automatically created: {pr_id} due to 5 occurrences of '{description}'.")

    def get_all_tickets(self):
        return self.tickets

    def get_ticket(self, ticket_id):
        for ticket in self.tickets:
            if ticket.ticket_id == ticket_id:
                return ticket
        return None

    def update_ticket_status(self, ticket_id, new_status):
        ticket = self.get_ticket(ticket_id)
        if not ticket:
            raise ValueError("Wrong ticket ID entered.")
        ticket.status = new_status
        self._save()
        app_logger.info(f"Ticket updated: {ticket_id} -> {new_status}")
        return ticket

    def close_ticket(self, ticket_id):
        ticket = self.get_ticket(ticket_id)
        if not ticket:
            raise ValueError("Wrong ticket ID entered.")
        ticket.status = "Closed"
        self._save()
        app_logger.info(f"Ticket closed: {ticket_id}")
        return ticket

    def delete_ticket(self, ticket_id):
        ticket = self.get_ticket(ticket_id)
        if not ticket:
            raise ValueError("Wrong ticket ID entered.")
        self.tickets.remove(ticket)
        self._save()
        app_logger.info(f"Ticket deleted: {ticket_id}")

    def check_sla_breaches(self):
        """Check all open tickets and mark as SLA Breached if elapsed past SLA_HOURS."""
        now = datetime.now()
        alerts = []
        for t in self.tickets:
            if t.status not in ["Closed", "SLA Breached"]:
                try:
                    created_time = datetime.strptime(t.created_at, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    continue
                
                sla_hrs = SLA_HOURS.get(t.priority, 24)
                elapsed = now - created_time
                elapsed_hrs = elapsed.total_seconds() / 3600
                
                escalate_msg = None
                
                # Q5. Escalation alerts: P1 > 30m, P2 > 2h
                if t.priority == "P1" and elapsed_hrs >= 0.5 and t.status != "SLA Breached":
                    escalate_msg = f"ESCALATION: {t.ticket_id} (P1) is unresolved after 30 mins!"
                elif t.priority == "P2" and elapsed_hrs >= 2 and t.status != "SLA Breached":
                    escalate_msg = f"ESCALATION: {t.ticket_id} (P2) is unresolved after 2 hours!"

                # Q4. SLA Breach check
                if elapsed_hrs >= sla_hrs:
                    t.status = "SLA Breached"
                    escalate_msg = f"SLA BREACHED: {t.ticket_id} limit of {sla_hrs} hours exceeded!"
                    app_logger.error(f"SLA breached: {t.ticket_id}")
                
                if escalate_msg:
                    alerts.append(escalate_msg)
                    
        self._save()
        return set(alerts) # Unique alerts
