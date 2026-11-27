"""
Simulated CircuitPython adafruit_dht.DHT22 module for PC unit testing.
Matches the adafruit_dht.DHT22 API (.temperature, .humidity, .exit()).
"""


class DHT22:
    def __init__(self, pin, use_pulseio: bool = True):
        self.pin = pin
        self.use_pulseio = use_pulseio
        self._temperature: float | None = 22.0
        self._humidity: float | None = 55.0

    @property
    def temperature(self) -> float | None:
        """Returns temperature in Celsius, or None on read failure."""
        return self._temperature

    @property
    def humidity(self) -> float | None:
        """Returns relative humidity in %, or None on read failure."""
        return self._humidity

    def exit(self) -> None:
        """Releases resources (no-op in mock)."""
        pass
