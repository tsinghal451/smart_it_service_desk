import psutil
from tickets import TicketManager
from logger import app_logger

class Monitor:
    def __init__(self, ticket_manager: TicketManager):
        self.ticket_manager = ticket_manager

    def check_system_health(self):
        try:
            cpu_usage = psutil.cpu_percent(interval=1)
            ram_usage = psutil.virtual_memory().percent
            
            disk_usage_info = psutil.disk_usage('/')
            disk_free_percent = disk_usage_info.free / disk_usage_info.total * 100

            alerts = []
            if cpu_usage > 90:
                alerts.append(f"High CPU Usage: {cpu_usage}% (limit 90%)")
            if ram_usage > 95:
                alerts.append(f"High RAM Usage: {ram_usage}% (limit 95%)")
            if disk_free_percent < 10:
                alerts.append(f"Low Disk Space: Only {disk_free_percent:.2f}% free (limit 10%)")

            if alerts:
                desc = " | ".join(alerts)
                app_logger.critical(f"System Health Alert: {desc}")
                
                # Auto generate ticket with P1 priority
                self.ticket_manager.create_ticket(
                    name="System AutoMonitor",
                    department="IT Infrastructure",
                    description=desc,
                    category="System Alert",
                    priority="P1"
                )
                return f"Alert triggered & Ticket created for: {desc}"
            else:
                app_logger.info(f"System normal: CPU {cpu_usage}%, RAM {ram_usage}%, Disk Free {disk_free_percent:.2f}%")
                return f"System normal: CPU {cpu_usage}%, RAM {ram_usage}%, Disk Free {disk_free_percent:.2f}%"
                
        except Exception as e:
            app_logger.error(f"Monitoring error: {str(e)}")
            return f"Monitoring error: {str(e)}"
