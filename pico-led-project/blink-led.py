from machine import Pin
import time

led = Pin(1, Pin.OUT)

try:
    while True:
        print("LED ON")
        led.on()
        time.sleep(1)
        print("LED OFF")
        led.off()
        time.sleep(1)
except KeyboardInterrupt:
    print("Program stopped by user.")
finally:
    led.off()
    print("Exiting program.")