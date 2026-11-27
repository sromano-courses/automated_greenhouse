"""
Live execution script for the Automated Greenhouse on physical Raspberry Pi hardware.
Run on the Raspberry Pi with: python main.py
"""
import time
from automated_greenhouse import AutomatedGreenhouse
from automated_greenhouse_error import AutomatedGreenhouseError


def main():
    print("=== Automated Greenhouse ===")
    print("Press Ctrl+C to stop.\n")

    gh = AutomatedGreenhouse()

    try:
        while True:
            try:
                gh.manage_ventilation()
                if gh.storm_alert:
                    print(f"[STORM OVERRIDE] Button Pressed! Vent Forced Closed ({gh.vent_angle:.0f}°)")
                else:
                    temp, hum = gh.read_climate()
                    print(f"[AUTO CLIMATE] Temp: {temp:.1f}°C | Humidity: {hum:.1f}% | Vent Angle: {gh.vent_angle:.0f}°")
            except AutomatedGreenhouseError as err:
                print(f"[SENSOR WARNING] {err} — keeping current vent angle ({gh.vent_angle:.0f}°)")
            time.sleep(2.0)
    except KeyboardInterrupt:
        print("\nClosing roof vent and shutting down Automated Greenhouse...")
        gh.set_vent_angle(0.0)
    finally:
        gh.cleanup()


if __name__ == "__main__":
    main()
