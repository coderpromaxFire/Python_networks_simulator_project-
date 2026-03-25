import random
import time

# ---------------- ERROR CONTROL (PARITY) ----------------
def add_parity(data):
    parity = len(data) % 2
    return data + str(parity)

def check_parity(data):
    return len(data) % 2 == 0


# ---------------- FRAME ----------------
class Frame:
    def __init__(self, src, dest, data):
        self.srcMAC = src
        self.destMAC = dest
        self.data = add_parity(data)


# ---------------- DEVICE ----------------
class Device:
    def __init__(self, mac):
        self.mac = mac

    def receive(self, frame):
        print(f"Device {self.mac} checking frame...")

        if not check_parity(frame.data):
            print("Error detected in data! ❌")
            return False

        if frame.destMAC == self.mac:
            print(f"Device {self.mac} received: {frame.data[:-1]} ✅")
            print("ACK sent\n")
            return True
        return False


# ---------------- HUB ----------------
class Hub:
    def __init__(self):
        self.devices = []

    def connect(self, device):
        self.devices.append(device)

    def broadcast(self, frame):
        print("\n[Hub Broadcasting]")
        for device in self.devices:
            device.receive(frame)


# ---------------- SWITCH ----------------
class Switch:
    def __init__(self):
        self.mac_table = {}
        self.devices = []

    def connect(self, device):
        self.devices.append(device)

    def csma_cd(self):
        print("Checking channel (CSMA/CD)...")
        if random.choice([True, False]):
            print("Collision detected! Retrying...\n")
            time.sleep(1)
            return False
        return True

    def send(self, frame, sender):
        # Access Control
        while not self.csma_cd():
            pass

        # Learn MAC
        self.mac_table[frame.srcMAC] = sender

        print("[Switch Processing Frame]")

        # Flow Control (Stop & Wait)
        if frame.destMAC in self.mac_table:
            print(f"Direct sending to {frame.destMAC}")
            success = self.mac_table[frame.destMAC].receive(frame)
            if success:
                print("ACK received → Sending next frame\n")
        else:
            print("Unknown destination → Broadcasting")
            for device in self.devices:
                if device != sender:
                    device.receive(frame)


# ---------------- BRIDGE ----------------
class Bridge:
    def __init__(self):
        self.network1 = []
        self.network2 = []

    def connect_network1(self, device):
        self.network1.append(device)

    def connect_network2(self, device):
        self.network2.append(device)

    def forward(self, frame):
        print("\n[Bridge Forwarding]")
        for device in self.network1 + self.network2:
            device.receive(frame)


# ---------------- MAIN ----------------
if __name__ == "__main__":

    print("\n===== TEST CASE 1: TWO DEVICES =====")
    d1 = Device("A")
    d2 = Device("B")

    frame = Frame("A", "B", "Hello B")
    d2.receive(frame)


    print("\n===== TEST CASE 2: HUB (STAR TOPOLOGY) =====")
    devices = [Device(chr(65+i)) for i in range(5)]

    hub = Hub()
    for d in devices:
        hub.connect(d)

    frame = Frame("A", "C", "Hello from A to C")
    hub.broadcast(frame)


    print("\n===== TEST CASE 3: SWITCH =====")
    switch = Switch()
    for d in devices:
        switch.connect(d)

    frame1 = Frame("A", "D", "Message 1")
    switch.send(frame1, devices[0])

    frame2 = Frame("D", "A", "Reply")
    switch.send(frame2, devices[3])

    frame3 = Frame("A", "D", "Message again")
    switch.send(frame3, devices[0])

    print("Broadcast domains = 1")
    print("Collision domains = 5\n")


    print("\n===== TEST CASE 4: TWO HUBS + SWITCH =====")
    hub1_devices = [Device(f"H1_{i}") for i in range(5)]
    hub2_devices = [Device(f"H2_{i}") for i in range(5)]

    hub1 = Hub()
    hub2 = Hub()

    for d in hub1_devices:
        hub1.connect(d)

    for d in hub2_devices:
        hub2.connect(d)

    switch2 = Switch()
    for d in hub1_devices + hub2_devices:
        switch2.connect(d)

    frame = Frame("H1_0", "H2_3", "Hello across hubs")
    switch2.send(frame, hub1_devices[0])

    print("Broadcast domains = 1")
    print("Collision domains = 2")