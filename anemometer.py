import threading
import time
import os
import RPi.GPIO as GPIO
from dotenv import load_dotenv
load_dotenv()

PIN = int(os.getenv("SENSOR_PIN"))
PULSES_PER_REV = 1
MPS_PER_RPS = 1.492

_pulse_count = 0
_rpm = 0.0
_wind_speed = 0.0
_running = False
_thread = None
_lock = threading.Lock()


def _pulse(channel):
    global _pulse_count
    with _lock:
        _pulse_count += 1


def _worker():
    global _rpm, _wind_speed

    while _running:
        time.sleep(1)

        with _lock:
            pulses = _pulse_count
            globals()["_pulse_count"] = 0

        rps = pulses / PULSES_PER_REV
        _rpm = rps * 60
        _wind_speed = rps * MPS_PER_RPS


def start():
    global _running, _thread

    GPIO.setmode(GPIO.BCM)
    GPIO.setup(PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    GPIO.add_event_detect(
        PIN,
        GPIO.FALLING,
        callback=_pulse,
        bouncetime=5
    )

    _running = True
    _thread = threading.Thread(target=_worker, daemon=True)
    _thread.start()


def stop():
    global _running
    _running = False
    GPIO.cleanup()


def get_rpm():
    return _rpm


def get_wind_speed():
    return _wind_speed
