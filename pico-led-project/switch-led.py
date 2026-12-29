from machine import Pin
import time

switch = Pin(0, Pin.IN, Pin.PULL_DOWN)
led = Pin(1, Pin.OUT)

try:
    while True:
        if switch.value() == 1:
            print("LED ON")
            led.on()
        else:
            print("LED OFF")
            led.off()
        time.sleep(1)
except KeyboardInterrupt:
    print("Program stopped by user.")
finally:
    led.off()
    print("Exiting program.")