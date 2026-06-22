import network
import socket
import camera
import time
import urandom
import machine

SSID = "Vijay"
PASSWORD = "vijay8955"

SERVER_IP = "10.68.196.30"   
PORT = 5000

words = ["rock", "arch", "black hat", "tree", "water", "fish"]


# ==============================
# Convert integer → bits
# ==============================
def int_to_bits(value, bits):
    out = []
    for i in range(bits):
        out.append((value >> (bits - 1 - i)) & 1)
    return out


# ==============================
# Embed message into image (LSB)
# ==============================
def embed_message(img_bytes, message):

    msg_bytes = message.encode()
    msg_len = len(msg_bytes)

    data = bytearray(img_bytes)
    bits = []

    # store message length (16 bits)
    bits += int_to_bits(msg_len, 16)

    # store message
    for byte in msg_bytes:
        bits += int_to_bits(byte, 8)

    offset = 500  # skip JPEG header

    # safety check
    if len(bits) > (len(data) - offset):
        print("Message too large!")
        return img_bytes

    # embed bits
    for i in range(len(bits)):
        data[offset + i] = (data[offset + i] & 0xFE) | bits[i]

    return bytes(data)


# ==============================
# WIFI CONNECT
# ==============================
wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(SSID, PASSWORD)

print("Connecting WiFi...")

timeout = 15
while not wifi.isconnected():
    time.sleep(1)
    timeout -= 1

    if timeout == 0:
        print("WiFi failed, rebooting")
        machine.reset()

print("Connected:", wifi.ifconfig())


# ==============================
# CAMERA INIT
# ==============================
camera.init(0, format=camera.JPEG, framesize=camera.FRAME_QQVGA)
print("Camera ready")


# ==============================
# MAIN LOOP
# ==============================
while True:

    print("Capturing image...")
    buf = camera.capture()
    print("Image size:", len(buf))

    # random words
    w1 = words[urandom.getrandbits(8) % len(words)]
    w2 = words[urandom.getrandbits(8) % len(words)]

    message = w1 + "," + w2
    print("Hidden message:", message)

    # embed message
    new_img = embed_message(buf, message)

    try:
        print("Connecting to server...")
        s = socket.socket()
        s.connect((SERVER_IP, PORT))

        print("Sending image...")

        chunk = 1024
        for i in range(0, len(new_img), chunk):
            s.send(new_img[i:i+chunk])

        s.close()
        print("Image sent")

    except Exception as e:
        print("Send failed:", e)

    print("Waiting 30 seconds...\n")
    time.sleep(30)