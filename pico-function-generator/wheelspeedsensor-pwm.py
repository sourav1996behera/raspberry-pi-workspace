import math
import time
from machine import Pin
import rp2


# PIO state machine: toggles pin every (delay + 1) cycles at 100 kHz
@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW)
def wss_pio():
  wrap_target()
  pull(noblock)  # Load new half-period delay from TX FIFO if available
  mov(x, osr)  # Keep last valid delay in X
  set(pins, 1)  # Rising edge
  mov(y, x)
  label("high_loop")
  jmp(y_dec, "high_loop")
  set(pins, 0)  # Falling edge
  mov(y, x)
  label("low_loop")
  jmp(y_dec, "low_loop")
  wrap()


class WheelSpeedSimulator:

  def __init__(self, pin_num=15, teeth=48, tire_diameter_mm=635):
    self.pin = Pin(pin_num, Pin.OUT)
    self.teeth = teeth
    # Tire circumference in meters
    self.circumference_m = (tire_diameter_mm / 1000.0) * math.pi
    self.pio_freq = 100_000  # 100 kHz PIO clock (10 µs resolution)

    self.sm = rp2.StateMachine(0, wss_pio, freq=self.pio_freq, set_base=self.pin)
    self.speed_kmh = 0.0
    self.freq_hz = 0.0

  def set_speed_kmh(self, speed_kmh):
    self.speed_kmh = max(0.0, float(speed_kmh))

    if self.speed_kmh == 0:
      self.sm.active(0)
      self.pin.value(0)
      self.freq_hz = 0.0
      return

    # Speed (m/s) -> wheel rev/s -> tooth pulses/s (Hz)
    speed_ms = self.speed_kmh / 3.6
    wheel_rps = speed_ms / self.circumference_m
    self.freq_hz = wheel_rps * self.teeth

    # Calculate half-period in PIO clock cycles (minus 2 overhead cycles)
    half_period_cycles = int((self.pio_freq / (2.0 * self.freq_hz)) - 2)
    half_period_cycles = max(1, half_period_cycles)

    self.sm.put(half_period_cycles)
    if not self.sm.active():
      self.sm.active(1)

  def stop(self):
    self.sm.active(0)
    self.pin.value(0)


# --- Main Execution ---
# Typical passenger car: 48-tooth ABS tone ring, ~635 mm tire diameter (e.g., 205/55R16)
wss = WheelSpeedSimulator(pin_num=15, teeth=48, tire_diameter_mm=635)

try:
  wss.set_speed_kmh(30)
  print(
      f"Initial: {wss.speed_kmh} km/h -> {wss.freq_hz:.2f} Hz on GP15 (50% duty)"
  )

  while True:
    user_input = input("\nEnter speed in km/h (0 to stop, q to quit): ").strip()
    if user_input.lower() == "q":
      break
    try:
      new_speed = float(user_input)
      wss.set_speed_kmh(new_speed)
      print(f"Set to {wss.speed_kmh:.1f} km/h -> {wss.freq_hz:.2f} Hz")
    except ValueError:
      print("Invalid number. Enter a speed like 0, 15.5, or 120.")

except KeyboardInterrupt:
  pass
finally:
  wss.stop()
  print("\nWheel speed signal stopped.")
