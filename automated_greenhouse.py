import math
import time
try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO

try:
    import board
    import adafruit_dht
    DHT_PIN_BOARD = board.D4
except (ImportError, NotImplementedError, RuntimeError):
    from mock import DHT22 as adafruit_dht
    DHT_PIN_BOARD = 7

from automated_greenhouse_error import AutomatedGreenhouseError


class AutomatedGreenhouse:
    """
    Automated Greenhouse Ventilation Controller (2 Sensors + 1 Actuator).
    - Sensor 1: DHT22 Temperature & Humidity Sensor on Pin 7 (BOARD mode / board.D4).
    - Sensor 2: Manual Storm Override Pushbutton on Pin 16 (BOARD mode, PUD_UP).
    - Actuator 1: SG90 Roof Vent Servo Motor on Pin 12 (BOARD mode, 50Hz PWM).
    """

    DHT_PIN = 7
    BUTTON_PIN = 16
    SERVO_PIN = 12
    SERVO_SETTLE_DELAY = 0.25
    DHT_MAX_RETRIES = 3
    DHT_RETRY_DELAY = 0.5

    def __init__(self):
        GPIO.setmode(GPIO.BOARD)
        GPIO.setwarnings(False)
        GPIO.setup(self.BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        GPIO.setup(self.SERVO_PIN, GPIO.OUT)

        self.dht_sensor = adafruit_dht.DHT22(DHT_PIN_BOARD)
        self.servo = GPIO.PWM(self.SERVO_PIN, 50)
        self.servo.start(0.0)

        self.vent_angle = 0.0
        self.storm_alert = False

    def set_vent_angle(self, angle: float) -> None:
        """
        User Story 1: Positions the roof vent servo between 0.0 and 180.0 degrees.
        Duty cycle formula: (angle / 18.0) + 2.0
        """
        pass
        
    def change_servo_angle(self, duty_cycle: float) -> None:
        """Helper method that sends the duty cycle to the PWM controller and clears jitter."""
        self.servo.ChangeDutyCycle(duty_cycle)
        time.sleep(self.SERVO_SETTLE_DELAY)
        self.servo.ChangeDutyCycle(0.0)

    def _read_dht_with_retry(self) -> tuple[float, float]:
        """Reads temperature and humidity via CircuitPython DHT22 API with smart retries."""
        last_error: Exception | None = None
        for attempt in range(self.DHT_MAX_RETRIES):
            try:
                temp = self.dht_sensor.temperature
                hum = self.dht_sensor.humidity
                if temp is not None and hum is not None:
                    return (temp, hum)
            except RuntimeError as exc:
                last_error = exc
            if attempt < self.DHT_MAX_RETRIES - 1:
                time.sleep(self.DHT_RETRY_DELAY)

        if last_error is not None:
            raise AutomatedGreenhouseError(f"DHT22 sensor read failed after retries: {last_error}") from last_error
        raise AutomatedGreenhouseError("DHT22 sensor returned None after retries.")

    def read_climate(self) -> tuple[float, float]:
        """
        User Story 2: Reads and validates (temperature, humidity) from the DHT22 sensor.
        Valid ranges: temp in [-40.0, 80.0], humidity in [0.0, 100.0].
        """
        pass

    def is_storm_override_active(self) -> bool:
        """
        User Story 3: Checks whether the manual storm override button on Pin 16 is pressed (GPIO.LOW).
        """
        pass

    def manage_ventilation(self) -> None:
        """
        User Story 4: Regulates roof vent based on manual storm override and climate thresholds.
        """
        pass

    def cleanup(self) -> None:
        self.servo.stop()
        if hasattr(self.dht_sensor, "exit"):
            self.dht_sensor.exit()
        GPIO.cleanup()
