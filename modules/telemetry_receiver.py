class TelemetryReceiver:
    def __init__(self, bus):
        self.bus = bus

    def listen(self):
        # Aqui entra futuramente MQTT / HTTPS / WebSocket
        # Por enquanto apenas simulação
        sample = {"device_id": "X123", "heart_rate": 82}
        self.bus.publish("telemetry_received", sample)
