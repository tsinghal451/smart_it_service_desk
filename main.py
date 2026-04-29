import sys
from tickets import TicketManager
from monitor import Monitor
from reports import ReportGenerator
import utils

def main_menu():
    tm = TicketManager()
    mon = Monitor(tm)
    rep = ReportGenerator(tm)

    while True:
        try:
            print("\n=== Smart IT Service Desk ===")
            print("1. Create Ticket")
            print("2. View All Tickets")
            print("3. Search Ticket by ID")
            print("4. Update Ticket Status")
            print("5. Close Ticket")
            print("6. Delete Ticket")
            print("7. Check System Health (Monitor)")
            print("8. Check SLA Breaches / Alerts")
            print("9. Generate Daily Summary Report")
            print("10. Generate Monthly Trend Report")
            print("0. Exit")
            
            choice = input("Select an option: ")
            
            if choice == "1":
                name = input("Employee Name: ")
                dept = input("Department: ")
                desc = input("Issue Description: ")
                cat = input("Category (Incident / Service Request): ")
                try:
                    t = tm.create_ticket(name, dept, desc, cat)
                    print(f"Ticket Created: {t.ticket_id} (Priority: {t.priority})")
                except ValueError as e:
                    print(f"Error: {e}")
            elif choice == "2":
                tickets = tm.get_all_tickets()
                if not tickets:
                    print("No tickets found.")
                for t in tickets:
                    print(f"[{t.ticket_id}] {t.status} | Priority: {t.priority} | Desc: {t.description} | Type: {t.__class__.__name__}")
            elif choice == "3":
                tid = input("Enter Ticket ID: ")
                t = tm.get_ticket(tid)
                if t:
                    print(f"\n--- Ticket Info ---")
                    for k, v in t.to_dict().items():
                        print(f"{k.capitalize()}: {v}")
                else:
                    print("Ticket not found.")
            elif choice == "4":
                tid = input("Enter Ticket ID: ")
                status = input("New Status (Open / In Progress / Closed): ")
                try:
                    tm.update_ticket_status(tid, status)
                    print(f"Ticket {tid} updated to '{status}'.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif choice == "5":
                tid = input("Enter Ticket ID: ")
                try:
                    tm.close_ticket(tid)
                    print(f"Ticket {tid} closed.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif choice == "6":
                tid = input("Enter Ticket ID: ")
                try:
                    tm.delete_ticket(tid)
                    print(f"Ticket {tid} deleted.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif choice == "7":
                print("Checking System Health...")
                res = mon.check_system_health()
                print(res)
            elif choice == "8":
                alerts = tm.check_sla_breaches()
                if alerts:
                    print("\n--- NEW SLA ALERTS ---")
                    for a in alerts:
                        print(a)
                else:
                    print("No new SLA breaches or escalations.")
            elif choice == "9":
                print(rep.generate_daily_summary())
            elif choice == "10":
                print(rep.generate_monthly_trend())
            elif choice == "0":
                print("Exiting...")
                break
            else:
                utils.log_event(f"Error: Invalid menu input '{choice}'")
                print("Invalid choice. Please enter a valid number from 0-10.")
        except Exception as e:
            utils.log_event(f"Unexpected Menu Error: {e}")
            print(f"An unexpected error occurred. See logs.")

if __name__ == "__main__":
    main_menu()
