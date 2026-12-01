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
                print("Do YOUR things!")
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
