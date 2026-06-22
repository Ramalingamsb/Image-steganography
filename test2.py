import socket

HOST = "0.0.0.0"
PORT = 5000

def extract_message(img_bytes):

    offset = 500
    bits = []

    for b in img_bytes[offset:]:
        bits.append(b & 1)

    msg_len = 0
    for i in range(16):
        msg_len = (msg_len << 1) | bits[i]

    index = 16
    message_bytes = []

    for _ in range(msg_len):
        byte = 0
        for _ in range(8):
            byte = (byte << 1) | bits[index]
            index += 1
        message_bytes.append(byte)

    return bytes(message_bytes).decode()


server = socket.socket()
server.bind(("0.0.0.0", 5000))
server.listen(5)

print("Server listening...")

while True:

    conn, addr = server.accept()
    print("Connected:", addr)

    data = b''

    while True:
        packet = conn.recv(4096)
        if not packet:
            break
        data += packet

    conn.close()

    with open("image.jpg", "wb") as f:
        f.write(data)

    print("Image saved")

    print("Hidden message:", extract_message(data))