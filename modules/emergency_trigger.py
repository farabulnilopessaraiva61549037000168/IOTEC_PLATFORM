class EmergencyTrigger:
    def __init__(self, bus):
        bus.subscribe("anomaly_detected", self.trigger)

    def trigger(self, data):
        # Aqui futuramente entra integração com serviços externos autorizados
        print("Emergency event registered:", data)
