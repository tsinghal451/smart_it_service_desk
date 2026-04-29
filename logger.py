import logging
import os

# Ensure data directory exists before setting up logger
DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

LOG_FILE = os.path.join(DATA_DIR, "logs.txt")

def setup_logger():
    """Sets up the application logger."""
    logger = logging.getLogger("SmartITServiceDesk")
    
    # Check if handlers are already configured to prevent duplicate logs
    if not logger.handlers:
        logger.setLevel(logging.INFO)

        # File Handler
        file_handler = logging.FileHandler(LOG_FILE)
        file_handler.setLevel(logging.INFO)

        # Console Handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING) # Display warnings and above on console

        # Formatter
        formatter = logging.Formatter('[%(asctime)s] [%(levelname)s] - %(message)s', '%Y-%m-%d %H:%M:%S')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger

# Create a global logger instance
app_logger = setup_logger()
