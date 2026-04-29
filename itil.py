from logger import app_logger
from tickets import TicketManager, ChangeRecord

class ITILManager:
    def __init__(self, ticket_manager: TicketManager):
        self.tm = ticket_manager

    def request_change(self, name, department, description, priority="P3"):
        """Creates a Change Record."""
        if not description.strip():
            raise ValueError("Change description cannot be empty")
            
        ticket_id = self.tm.generate_id()
        cr = ChangeRecord(
            ticket_id=ticket_id, 
            name=name, 
            department=department, 
            description=description, 
            category="Change Request", 
            priority=priority, 
            status="Pending Approval"
        )
        
        self.tm.tickets.append(cr)
        self.tm._save()
        app_logger.info(f"Change Record created: {ticket_id}")
        return cr

    def approve_change(self, ticket_id):
        """Approves a pending change record."""
        ticket = self.tm.get_ticket(ticket_id)
        if not ticket or not isinstance(ticket, ChangeRecord):
            raise ValueError("Invalid Change Record ID.")
        
        ticket.status = "Approved"
        self.tm._save()
        app_logger.info(f"Change Record approved: {ticket_id}")
        return ticket
