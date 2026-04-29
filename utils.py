import os
import json
import csv
from logger import app_logger

DATA_DIR = "data"
TICKETS_FILE = os.path.join(DATA_DIR, "tickets.json")
PROBLEMS_FILE = os.path.join(DATA_DIR, "problems.json")
BACKUP_FILE = os.path.join(DATA_DIR, "backup.csv")

def ensure_data_dir():
    """Ensure that the data directory and required files exist."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        
    if not os.path.exists(TICKETS_FILE):
        with open(TICKETS_FILE, 'w') as f:
            json.dump([], f)
            
    if not os.path.exists(PROBLEMS_FILE):
        with open(PROBLEMS_FILE, 'w') as f:
            json.dump([], f)

def log_event(event_message, level="info"):
    """Wrapper for backward compatibility, but we encourage using app_logger directly."""
    if level == "error":
        app_logger.error(event_message)
    elif level == "warning":
        app_logger.warning(event_message)
    elif level == "critical":
        app_logger.critical(event_message)
    else:
        app_logger.info(event_message)

def load_tickets(file_path=TICKETS_FILE):
    """Load existing ticket records when application starts."""
    ensure_data_dir()
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        app_logger.error(f"Error: File not found ({file_path})")
        return []
    except json.JSONDecodeError:
        app_logger.error(f"Error: JSON decode error ({file_path})")
        return []

def save_tickets(tickets_data, file_path=TICKETS_FILE):
    """Store all ticket data into JSON."""
    ensure_data_dir()
    with open(file_path, 'w') as f:
        json.dump(tickets_data, f, indent=4)

def backup_tickets(tickets_data):
    """Create automatic backup of ticket records into backup.csv."""
    ensure_data_dir()
    if not tickets_data:
        return
    
    # Gather all potential keys, since derived classes like ProblemRecord have extra fields
    keys = set()
    for t in tickets_data:
        keys.update(t.keys())
    keys = list(keys)
    
    with open(BACKUP_FILE, 'w', newline='') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(tickets_data)
        
    app_logger.info("Backup completed successfully.")

