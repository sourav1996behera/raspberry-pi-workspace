from machine import Pin, PWM
import time

OUTPUT_PIN = 15     # GPIO 15 (Physical Pin 20)
FREQUENCY_HZ = 50   # Pico PWM minimum is ~8 Hz
DUTY_PERCENT = 30   # 0% to 100%

pwm = PWM(Pin(OUTPUT_PIN))  # Initialize PWM on the specified GPIO pin

def set_square_wave(frequency_hz, duty_percent):
    # Validate frequency and duty cycle values
    if not 8 <= frequency_hz <= 5_000_000:
        raise ValueError("Frequency must be between 8 Hz and 5,000,000 Hz")
    if not 0 <= duty_percent <= 100:
        raise ValueError("Duty cycle must be between 0% and 100%")
    # Set the PWM frequency and duty cycle
    pwm.freq(int(frequency_hz))
    pwm.duty_u16(round(duty_percent * 65535 / 100))

def stop():
    # Stop the PWM output and deinitialize the PWM object
    pwm.duty_u16(0)
    pwm.deinit()
    Pin(OUTPUT_PIN, Pin.OUT).low()

try:
    # Set the square wave parameters and start output
    set_square_wave(FREQUENCY_HZ, DUTY_PERCENT)
    print(f"Square wave on GPIO {OUTPUT_PIN}: {FREQUENCY_HZ} Hz, {DUTY_PERCENT}% duty, 3.3 V")

    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("Program stopped.")

finally:
    stop()