# pyright: reportUndefinedVariable=false
import math
import time
from machine import Pin
import rp2


@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW)
def wss_pio():
  wrap_target()
  pull(noblock)
  mov(x, osr)
  set(pins, 1)
  mov(y, x)
  label("high_loop")
  jmp(y_dec, "high_loop")
  set(pins, 0)
  mov(y, x)
  label("low_loop")
  jmp(y_dec, "low_loop")
  wrap()


class WheelSpeedSimulator:

  def __init__(self, pin_num=15, teeth=48, tire_diameter_mm=635):
    self.pin = Pin(pin_num, Pin.OUT)
    self.teeth = teeth
    self.circumference_m = (tire_diameter_mm / 1000.0) * math.pi
    self.pio_freq = 100_000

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

    speed_ms = self.speed_kmh / 3.6
    wheel_rps = speed_ms / self.circumference_m
    self.freq_hz = wheel_rps * self.teeth

    half_period_cycles = int((self.pio_freq / (2.0 * self.freq_hz)) - 2)
    half_period_cycles = max(1, half_period_cycles)

    self.sm.put(half_period_cycles)
    if not self.sm.active():
      self.sm.active(1)

  def stop(self):
    self.sm.active(0)
    self.pin.value(0)


def run_csv_profile(wss, filename="speed_profile.csv", step_ms=20, loop=False):
  while True:
    with open(filename, "r") as f:
      header = f.readline()  # Skip header row

      first_line = f.readline().strip()
      if not first_line:
        print("CSV file is empty.")
        return

      t0, v0 = map(float, first_line.split(","))
      wss.set_speed_kmh(v0)

      start_ms = time.ticks_ms()
      next_print_s = 0.0  # Print immediately at t=0.0s, then every 0.5s

      for line in f:
        line = line.strip()
        if not line:
          continue
        t1, v1 = map(float, line.split(","))

        while True:
          elapsed_s = time.ticks_diff(time.ticks_ms(), start_ms) / 1000.0

          if elapsed_s >= t1:
            break

          if t1 > t0:
            ratio = (elapsed_s - t0) / (t1 - t0)
            current_speed = v0 + ratio * (v1 - v0)
          else:
            current_speed = v1

          wss.set_speed_kmh(current_speed)

          if elapsed_s >= next_print_s:
            print(
                f"t={elapsed_s:5.1f}s | Speed={wss.speed_kmh:5.1f} km/h |"
                f" Freq={wss.freq_hz:6.1f} Hz"
            )
            next_print_s += 0.5

          time.sleep_ms(step_ms)

        wss.set_speed_kmh(v1)
        t0, v0 = t1, v1

      print(f"End of profile reached at t={t0:.1f}s ({v0:.1f} km/h).")

    if not loop:
      break


# --- Main Execution ---
wss = WheelSpeedSimulator(pin_num=15, teeth=48, tire_diameter_mm=635)

try:
  print("Starting speed_profile.csv playback on GP15...")
  # Set loop=True if you want the drive cycle to repeat continuously
  run_csv_profile(wss, filename="speed_profile.csv", step_ms=20, loop=False)
except OSError:
  print("Error: 'speed_profile.csv' not found on Pico. Upload it first.")
except KeyboardInterrupt:
  print("\nPlayback interrupted by user.")
finally:
  wss.stop()
  print("Wheel speed signal stopped.")
