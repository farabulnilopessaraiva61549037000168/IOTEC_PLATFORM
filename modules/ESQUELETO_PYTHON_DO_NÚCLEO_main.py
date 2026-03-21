from core.event_bus import EventBus
from devices.telemetry_receiver import TelemetryReceiver
from health.vitals_analyzer import VitalsAnalyzer
from security.emergency_trigger import EmergencyTrigger
from compliance.audit_logger import AuditLogger

bus = EventBus()

telemetry = TelemetryReceiver(bus)
vitals = VitalsAnalyzer(bus)
emergency = EmergencyTrigger(bus)
audit = AuditLogger(bus)

def start():
    telemetry.listen()

if __name__ == "__main__":
    start()
