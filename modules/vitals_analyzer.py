class VitalsAnalyzer:
    def __init__(self, bus):
        bus.subscribe("telemetry_received", self.process)

    def process(self, data):
        hr = data.get("heart_rate")
        if hr and (hr < 40 or hr > 160):
            return {"alert": "anomaly", "device": data["device_id"]}
