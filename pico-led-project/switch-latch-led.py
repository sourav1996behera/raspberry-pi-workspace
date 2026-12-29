from machine import Pin
import time

switch = Pin(0, Pin.IN, Pin.PULL_DOWN)
led = Pin(1, Pin.OUT)

# Initial states
button_state = False
last_read = switch.value()
stable_read = last_read
last_change_ms = time.ticks_ms()

debounce_ms = 50

def judge_button_state():
    global button_state, last_read, last_change_ms, stable_read

    now = time.ticks_ms()
    reading = switch.value()

    # Detect changes in raw button input
    if reading != last_read:
        last_change_ms = now
        last_read = reading

    # Accept change only after debounce
    if time.ticks_diff(now, last_change_ms) >= debounce_ms:

        if reading != stable_read:
            previous_state = stable_read
            stable_read = reading

            # Toggle only on ON -> OFF transition
            if previous_state == 1 and stable_read == 0:
                button_state = not button_state
                print("Button State:", "ON" if button_state else "OFF")

    return "ON" if button_state else "OFF"

# Main program
try:
    while True:
        state = judge_button_state()
        led.value(1 if state == "ON" else 0)
        time.sleep_ms(10)

except KeyboardInterrupt:
    print("Program stopped by user.")

finally:
    print("Exiting program.")
    led.off()