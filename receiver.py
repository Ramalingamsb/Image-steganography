import socket

HOST = "0.0.0.0"
PORT = 5000

# ==============================
# Extract hidden message
# ==============================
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
            if index >= len(bits):
                return "Extraction failed"
            byte = (byte << 1) | bits[index]
            index += 1
        message_bytes.append(byte)

    try:
        return bytes(message_bytes).decode()
    except:
        return "Decode error"


# ==============================
# SERVER START
# ==============================
server = socket.socket()
server.bind((HOST, PORT))
server.listen(5)

print("Server listening...")

count = 0   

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

    # ==============================
    # SAVE IMAGE WITH COUNT
    # ==============================
    filename = f"image_{count}.jpg"

    with open(filename, "wb") as f:
        f.write(data)

    print("Saved:", filename)

    # ==============================
    # EXTRACT MESSAGE
    # ==============================
    message = extract_message(data)
    print("Hidden message:", message)

    print("-" * 40)

    count += 1   