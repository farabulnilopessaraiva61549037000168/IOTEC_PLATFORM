class AuditLogger:
    def __init__(self, bus):
        bus.subscribe("telemetry_received", self.log)

    def log(self, data):
        # Guarda somente eventos autorizados
        pass
