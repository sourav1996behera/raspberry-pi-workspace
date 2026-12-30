from machine import UART, Pin
import time

# Pico UART0: GP0 = TX (Pin 1), GP1 = RX (Pin 2)
print("UART0 on GP0/GP1 for NodeMCU communication.")
uart = UART(0, baudrate=9600, tx=Pin(0), rx=Pin(1))

# Physical LED on Pico is connected on GP5 (Pin 7)
led = Pin(5, Pin.OUT)
led.off()  # Ensure LED is off at start
print("Pico LED controller ready. Waiting for NodeMCU commands...")

try:
    while True:
        if uart.any():
            msg = uart.readline()
            if msg:
                text = (msg.decode() if isinstance(msg, bytes) else str(msg)).strip()
                print("Received from NodeMCU:", text)
                if text == "ON":
                    led.on()
                elif text == "OFF":
                    led.off()
                # Report actual Pico LED state back to NodeMCU
                status = "ON" if led.value() == 1 else "OFF"
                uart.write(status + "\n")
                print("Sent back:", status) 
        time.sleep(0.05)

except (KeyboardInterrupt, Exception) as e:
    stop_reason = str(e)
    
finally:
    led.off()
    time.sleep(0.1)
    print("\nProgram stopped:", stop_reason if "stop_reason" in locals() else "Unknown")
    print("Exiting program.")
