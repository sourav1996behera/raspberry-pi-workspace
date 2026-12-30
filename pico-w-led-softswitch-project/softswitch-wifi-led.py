import network
import socket
import time
from machine import Pin

# Wi-Fi configuration
SSID = "Airtel_sour_2007"
PASSWORD = "air73930"

# LED configuration
led = Pin(1, Pin.OUT)

# Soft switch state
soft_switch_state = False


def get_soft_switch_state():
    return "ON" if soft_switch_state else "OFF"


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)

    while not wlan.isconnected():
        time.sleep(0.5)

    print("Connected to Wi-Fi")
    print("IP Address:", wlan.ifconfig()[0])


def load_webpage():
    with open("softswitch.html", "r") as file:
        html = file.read()

    return html.replace(
        "{{STATE}}",
        get_soft_switch_state()
    )


def handle_web_request(client):
    global soft_switch_state

    request = client.recv(1024).decode()
    request_line = request.split("\r\n")[0]
    path = request_line.split(" ")[1]

    if path == "/on":
        soft_switch_state = True

    elif path == "/off":
        soft_switch_state = False

    response = load_webpage()

    client.send(
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: text/html\r\n"
        "Connection: close\r\n\r\n"
    )

    client.send(response)


def start_server():
    address = socket.getaddrinfo("0.0.0.0", 80)[0][-1]

    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(address)
    server.listen(1)
    server.settimeout(0.1)

    return server


# Main program
connect_wifi()
server = start_server()

previous_state = None

try:
    while True:
        state = get_soft_switch_state()

        if state != previous_state:
            print("Soft Switch:", state)
            previous_state = state

        led.value(1 if state == "ON" else 0)

        try:
            client, address = server.accept()
        except OSError:
            client = None

        if client:
            try:
                handle_web_request(client)
            finally:
                client.close()

        time.sleep_ms(10)

except KeyboardInterrupt:
    print("Program stopped by user.")

finally:
    server.close()
    print("Exiting program.")
    led.off()