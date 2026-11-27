import unittest
from unittest.mock import patch, PropertyMock

from automated_greenhouse import AutomatedGreenhouse, GPIO, adafruit_dht
from automated_greenhouse_error import AutomatedGreenhouseError



class AutomatedGreenhouseTest(unittest.TestCase):

    def setUp(self):
        GPIO.cleanup()
        self.gh = AutomatedGreenhouse()

    def tearDown(self):
        self.gh.cleanup()


if __name__ == "__main__":
    unittest.main()