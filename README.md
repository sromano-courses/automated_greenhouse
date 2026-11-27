# Automated Greenhouse

## Goal

The goal of this task is to develop an automated greenhouse ventilation system, which regulates internal temperature and relative humidity by controlling a motorized roof vent, while allowing a human operator to force the vent closed during storms via a manual override pushbutton.

Inside the greenhouse lies a **digital temperature and humidity sensor** (DHT22) that monitors the microclimate. To use it on real HW is necessary to install the library `adafruit-circuitpython-dht` (e.g. `pip3 install adafruit-circuitpython-dht`).

The roof of the greenhouse is equipped with a **servo motor** (SG90 9g) that opens and closes the ventilation skylight proportionally to the internal heat and humidity levels.

Finally, a **manual button** is mounted on the greenhouse wall. When pressed, the system immediately closes the roof vent to protect the crops from wind or hail, ignoring climate sensor readings.

To recap, the following sensors and actuators are present:

* One DHT22 digital temperature and humidity sensor.
* One tactile pushbutton for manual storm override control.
* One SG90 servo motor to open/close the greenhouse roof vent.

The communication between the main board and the other components happens with GPIO pins; GPIO communication is configured in **BOARD mode** (physical pin numbering 1–40). For further details on how to use the GPIO and sensor libraries refer to `mock.GPIO` and `mock.DHT22` (modeled after CircuitPython `adafruit_dht.DHT22`) in the source code.

Handle any error situation that you may encounter by throwing the `AutomatedGreenhouseError` exception.

---

## Hardware Wiring Summary (BOARD Mode)

| Component            | Pin Function          |        RPi Physical Pin (BOARD)         | Electrical Notes                                        |
|:---------------------|:----------------------|:---------------------------------------:|:--------------------------------------------------------|
| **DHT22 Sensor**     | `+` (`VCC`) / `-` (`GND`) |      Pin 1 (3.3V) / Pin 9 (`GND`)   | Powering from 3.3 V keeps data signal at 3.3 V          |
| **DHT22 Sensor**     | `OUT` (Data)          |          **Pin 7**           | Single-bus digital line (`board.D4` in CircuitPython)   |
| **Manual Button**    | Contact A / B         | **Pin 16**  / Pin 20 (`GND`) | Configured with `PUD_UP` (`LOW` when pressed)           |
| **SG90 Servo Motor** | Red (`VCC`) / Black (`GND`) |       Pin 2 (5V) / Pin 6 (`GND`)    | Powered from 5 V pin                                    |
| **SG90 Servo Motor** | Yellow (`PWM Signal`) |         **Pin 12**           | 50 Hz PWM (`duty = (angle / 18) + 2`)                   |

---

## Instructions

Take a look at the provided project, which contains the following classes:

* `AutomatedGreenhouse`: you will implement your control methods here.
* `AutomatedGreenhouseError`: exception that you will raise to handle errors.
* `AutomatedGreenhouseTest`: unit test suite to verify the system behavior.
* `mock.GPIO` & `mock.DHT22`: contain the mocked methods for GPIO and CircuitPython DHT22 functionalities.

Remember, you are **NOT ALLOWED** to modify the provided API in any way (i.e., class names, method names, parameter types, return types). You can however add fields, helper methods, or classes, as long as you comply with the provided API.

The requirements of the software system to be implemented are divided into a set of **USER STORIES**, which serve as a to-do list. Handle the requirements specified in the user stories one at a time in the provided order.

---

## User Stories

### 1. Proportional roof vent servo control

To regulate airflow, the system commands an SG90 servo motor connected on **pin 12 (BOARD mode)** operating at `50 Hz`.

The roof vent can be set to any angle between `0.0` degrees (fully closed) and `180.0` degrees. If an angle outside `[0.0, 180.0]` or not a finite number (`int` or `float`, excluding `bool`) is passed, raise an `AutomatedGreenhouseError`.

To calculate the PWM duty cycle corresponding to a target angle, use the standard formula:
`duty_cycle = (angle / 18.0) + 2.0`

Pass the calculated duty cycle to `self.change_servo_angle(duty_cycle: float) -> None` (which moves the servo and resets the PWM duty cycle to `0.0` after settling to avoid physical jitter), and store the current angle in `self.vent_angle`.

**Requirement**:

* Implement `AutomatedGreenhouse.set_vent_angle(angle: float) -> None` to position the roof vent and update `self.vent_angle`.

---

### 2. Microclimate temperature and humidity reading

A DHT22 digital climate sensor connected to **pin 7 (BOARD mode / `board.D4`)** measures the ambient temperature (°C) and relative humidity (%) inside the greenhouse.

The sensor is initialized in the constructor of the `AutomatedGreenhouse` class and stored in `self.dht_sensor` using the CircuitPython `adafruit_dht.DHT22` API (or `mock.DHT22` on PC), where readings are accessed via the `.temperature` and `.humidity` properties.

Because physical DHT22 sensors can occasionally fail a single 1-wire read (returning `None` or raising `RuntimeError`), `read_climate()` must retry transient failures (up to 3 attempts) before failing.

Valid physical operating ranges for the greenhouse sensor are:

* Temperature: between `-40.0` and `80.0` °C (inclusive).
* Relative Humidity: between `0.0` and `100.0` % (inclusive).

If the sensor still returns `None` / fails after retries, or returns non-numeric/non-finite values or values outside these physical ranges, raise an `AutomatedGreenhouseError`.

**Requirement**:

* Implement `AutomatedGreenhouse.read_climate() -> tuple[float, float]` to retrieve and validate `(temperature, humidity)`.

---

### 3. Manual pushbutton detection

A tactile pushbutton connected on **pin 16 (BOARD mode)** with an internal pull-up resistor (`GPIO.PUD_UP`, already configured in the constructor) allows the operator to activate manual storm protection.

Because the pin is configured in pull-up mode:

* **Zero value (`GPIO.LOW`)**: indicates that the manual button is **pressed** (storm override is active).
* **Non-Zero value (`GPIO.HIGH`)**: indicates that the button is **released** (normal automatic operation).
* If `GPIO.input` returns neither `0` (`GPIO.LOW`) nor `1` (`GPIO.HIGH`), raise an `AutomatedGreenhouseError`.

**Requirement**:

* Implement `AutomatedGreenhouse.is_storm_override_active() -> bool` to return `True` if the manual button is pressed (`GPIO.LOW`), or `False` otherwise.

---

### 4. General ventilation management (manual override + climate regulation)

The main control step `manage_ventilation() -> None` coordinates both the manual override button and automatic climate-driven regulation:

1. **Priority manual override**: Check `is_storm_override_active()`. When pressed (`True`), set `self.storm_alert = True` and **immediately close the roof vent (`angle = 0.0` degrees)** without reading or relying on climate thresholds.
2. **Automatic climate regulation**: When `is_storm_override_active()` is `False`, set `self.storm_alert = False`, call `read_climate()`, and position the roof vent as follows:
   * **Cool & Dry (T <= 24.0°C and Humidity <= 70.0%):** Fully close the vent (`angle = 0.0` degrees).
   * **High Heat or High Humidity (T > 28.0°C or Humidity > 80.0%):** Fully open the vent (`angle = 90.0` degrees).
   * **Moderate Warmth (all other intermediate valid conditions):** Partially open the vent (`angle = 45.0` degrees).

**Requirement**:

* Implement `AutomatedGreenhouse.manage_ventilation() -> None` to enforce priority manual storm protection and regulate ventilation based on climate conditions.
