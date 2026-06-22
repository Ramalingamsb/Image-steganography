import network
import socket
import camera
import time
import urandom
import machine

# ==============================
# CONFIG
# ==============================
SSID = 'bps'
PASSWORD = 'bps12345'

SERVER_IP = "192.168.4.2"   # ⚠️ Your PC IP after connecting to ESP WiFi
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
# Embed message into image
# ==============================
def embed_message(img_bytes, message):

    msg_bytes = message.encode()
    msg_len = len(msg_bytes)

    data = bytearray(img_bytes)
    bits = []

    bits += int_to_bits(msg_len, 16)

    for byte in msg_bytes:
        bits += int_to_bits(byte, 8)

    offset = 500

    if len(bits) > (len(data) - offset):
        print("Message too large!")
        return img_bytes

    for i in range(len(bits)):
        data[offset + i] = (data[offset + i] & 0xFE) | bits[i]

    return bytes(data)


# ==============================
# START AP MODE
# ==============================
ap = network.WLAN(network.AP_IF)
ap.active(True)

ap.config(essid=SSID, password=PASSWORD)

# Set static IP
ap.ifconfig(('192.168.4.1', '255.255.255.0', '192.168.4.1', '8.8.8.8'))

print("AP Started")
print("ESP32 IP:", ap.ifconfig()[0])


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

    w1 = words[urandom.getrandbits(8) % len(words)]
    w2 = words[urandom.getrandbits(8) % len(words)]

    message = w1 + "," + w2
    print("Hidden message:", message)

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