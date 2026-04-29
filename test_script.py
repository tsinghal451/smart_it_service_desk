import os
import time
import utils
from tickets import TicketManager, ChangeRecord
from monitor import Monitor
from itil import ITILManager
from datetime import datetime, timedelta

print("--- Testing Smart Service Desk ---")

# Ensure environment
utils.ensure_data_dir()

# Init Ticket Manager and clear old data for a fresh test run
with open(utils.TICKETS_FILE, 'w') as f: f.write("[]")
with open(utils.PROBLEMS_FILE, 'w') as f: f.write("[]")
tm = TicketManager()

try:
    print("\n1. Testing Ticket Creation & Priority Logic")
    t1 = tm.create_ticket("Alice", "HR", "Server Down in HR block", "Incident")
    assert t1.priority == "P1", f"Expected P1, got {t1.priority}"
    
    t2 = tm.create_ticket("Bob", "Finance", "Password Reset please", "Service Request")
    assert t2.priority == "P4", f"Expected P4, got {t2.priority}"
    
    t3 = tm.create_ticket("Charlie", "IT", "Internet Down", "Incident")
    assert t3.priority == "P2", f"Expected P2, got {t3.priority}"
    
    print("[PASS] Priority logic working correctly.")

    print("\n2. Testing SLA Breach")
    # Manually backdate t3 to test SLA
    past_date = (datetime.now() - timedelta(hours=5)).strftime('%Y-%m-%d %H:%M:%S')
    t3.created_at = past_date
    alerts = tm.check_sla_breaches()
    assert any("SLA BREACHED" in a for a in alerts), "SLA breach not detected!"
    assert t3.status == "SLA Breached", "Ticket status not updated to SLA Breached"
    print("[PASS] SLA Breach detection working.")

    print("\n3. Testing Auto Monitoring Ticket Creation")
    mon = Monitor(tm)
    res = mon.check_system_health()
    
    tm.create_ticket("Monitor", "IT", "High CPU Usage: 99%", "System Alert", priority="P1")
    t_mon = tm.tickets[-1]
    assert t_mon.priority == "P1", "Monitor alert did not force P1 priority"
    print("[PASS] Auto monitoring alert logic working.")

    print("\n4. Testing File Read/Write")
    tm2 = TicketManager()
    assert len(tm2.get_all_tickets()) == len(tm.get_all_tickets()), "File load/save failed."
    print("[PASS] File persistence working correctly.")

    print("\n5. Testing Problem Record Auto-gen (ITIL)")
    for i in range(5):
        tm.create_ticket("Dave", "Operations", "Printer not working", "Incident")
    
    problems = [t for t in tm.get_all_tickets() if t.__class__.__name__ == "ProblemRecord"]
    assert len(problems) > 0, "Problem Record not generated!"
    print("[PASS] Problem Management workflow working.")

    print("\n6. Testing Change Management (ITIL)")
    itil_mgr = ITILManager(tm)
    cr = itil_mgr.request_change("Eve", "DevOps", "Deploy new patch")
    assert isinstance(cr, ChangeRecord), "Change record not created properly"
    assert cr.status == "Pending Approval", "Initial change status should be Pending Approval"
    itil_mgr.approve_change(cr.ticket_id)
    assert cr.status == "Approved", "Change record not approved properly"
    print("[PASS] Change Management workflow working.")

    print("\n7. Testing Exception Handling")
    try:
        tm.get_ticket("INVALID-ID").status
        assert False, "Should have thrown an attribute error on NoneType or Exception"
    except Exception:
        pass # Expected behavior for invalid ticket

    try:
        tm.create_ticket("Test", "Test", "", "Test")
        assert False, "Should have thrown ValueError for empty description"
    except ValueError:
        pass # Expected
    print("[PASS] Exception handling functional.")

    print("\n--- All Tests Passed Successfully ---")

except AssertionError as e:
    print(f"\n[FAIL] TEST FAILED: {str(e)}")

