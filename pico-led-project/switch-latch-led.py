from machine import Pin
import time

switch = Pin(0, Pin.IN, Pin.PULL_DOWN)
led = Pin(1, Pin.OUT)

debounce_ms = 50
button_was_pressed = False
last_read = switch.value()
last_change_ms = time.ticks_ms()
led_state = False

def judge_button_state():
    global button_was_pressed, last_read, last_change_ms

    now = time.ticks_ms()
    button_read = switch.value()

    if button_read != last_read:
        last_read = button_read
        last_change_ms = now

    if time.ticks_diff(now, last_change_ms) < debounce_ms:
        return None

    if button_read == 1:
        button_was_pressed = True
        return "PRESSED"

    if button_was_pressed:
        button_was_pressed = False
        return "RELEASED"

    return "RELEASED_IDLE"


def set_led_from_button_state(button_state):
    global led_state

    if button_state == "RELEASED":
        led_state = not led_state
        led.value(led_state)
        print("Switch status:", "ON" if led_state else "OFF")

try:
    while True:
        button_state = judge_button_state()
        set_led_from_button_state(button_state)
        time.sleep_ms(10)
except KeyboardInterrupt:
    print("Program stopped by user.")
finally:
    led.off()
    print("Exiting program.")