import RPi.GPIO as GPIO
from dotenv import load_dotenv
import threading
import time
import math
import os

load_dotenv()

SENSOR_PIN = int(os.getenv("SENSOR_PIN", 17))
CUP_DIAMETER = float(os.getenv("CUP_DIAMETER", 0.3))
CALIBRATION_FACTOR = float(os.getenv("CALIBRATION_FACTOR", 1.0))
UPDATE_INTERVAL = float(os.getenv("UPDATE_INTERVAL", 1.0))

_pulse_count = 0
_lock = threading.Lock()
_thread = None
_running = False
_wind_speed = 0.0
_rpm = 0.0


def _pulse_callback(channel):
    global _pulse_count
    with _lock:
        _pulse_count += 1


def _reader_thread():
    global _wind_speed, _rpm
    circumference = math.pi * CUP_DIAMETER

    while _running:
        time.sleep(UPDATE_INTERVAL)

        with _lock:
            pulses = _pulse_count
            _pulse_count = 0

        revolutions = pulses
        _rpm = (revolutions / UPDATE_INTERVAL) * 60.0
        _wind_speed = (_rpm * circumference * CALIBRATION_FACTOR) / 60.0


def start():
    global _running, _thread
    if _running:
        return

    GPIO.setmode(GPIO.BCM)
    GPIO.setup(SENSOR_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.remove_event_detect(SENSOR_PIN)
    GPIO.add_event_detect(SENSOR_PIN, GPIO.RISING, callback=_pulse_callback, bouncetime=5)

    _running = True
    _thread = threading.Thread(target=_reader_thread, daemon=True)
    _thread.start()


def stop():
    global _running, _thread
    _running = False
    if _thread:
        _thread.join(timeout=2)
        _thread = None
    GPIO.remove_event_detect(SENSOR_PIN)
    GPIO.cleanup(SENSOR_PIN)


def get_wind_speed():
    return _wind_speed


def get_rpm():
    return _rpm
