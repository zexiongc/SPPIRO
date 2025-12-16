import asyncio
import struct
import sys
import threading
from datetime import datetime

from bleak import BleakScanner, BleakClient
from utilis import ps4_controller
import numpy as np

# BLE peripheral identifiers
TARGET_NAME   = "XIAO BLE"
SERVICE_UUID  = "12345678-1234-1234-1234-123456789abc"
CHAR_UUID     = "87654321-4321-4321-4321-abcdefabcdef"

# create a new log file per run, named with the current timestamp
DATA_FILENAME = datetime.now().strftime("data_%Y%m%d_%H%M%S.txt")

# shared state
joystick_values = None
angle1 = angle2 = angle3 = 0
high_flag = 0

def controller_thread():
    """ Continuously poll the PS4 controller. """
    global joystick_values
    joy = ps4_controller.controller_init()
    while True:
        joystick_values = ps4_controller.get_joystick_values(joy)

def joy_stick_to_data(joysticksValueIn):
    """ same as your existing mapping """
    global angle1, angle2, angle3, high_flag
    if joysticksValueIn is None:
        return [0,0,0,1500,1500]

    anchor1_e, anchor1_c, anchor2_e, anchor2_c, \
      high_v, low_v, cross_up, cross_down, \
      cross_left, cross_right, O_butt, X_butt, z,send_flag = joysticksValueIn

    # toggle mode
    if high_v and not high_flag:
        high_flag = 1
    if low_v and high_flag:
        high_flag = 0

    # compute pwms
    if high_flag:
        pwm_1 = 2000 if anchor1_c else np.interp(anchor1_e, [-1,1], [1500,1200])
        pwm_2 = 2000 if anchor2_c else np.interp(anchor2_e, [-1,1], [1500,1200])
    else:
        pwm_1 = 1800 if anchor1_c else np.interp(anchor1_e, [-1,1], [1500,1300])
        pwm_2 = 1800 if anchor2_c else np.interp(anchor2_e, [-1,1], [1500,1300])

    # compute angles
    angle1 =  1 if (cross_up and not cross_down) else -1 if (cross_down and not cross_up) else 0
    angle2 =  1 if (cross_left and not cross_right) else -1 if (cross_right and not cross_left) else 0
    angle3 =  1 if (O_butt and not X_butt) else   -1 if (X_butt and not O_butt) else 0

    # z overrides
    if z >  0.8: angle1 = angle2 = angle3 =  1
    if z < -0.8: angle1 = angle2 = angle3 = -1

    return [angle1, angle2, angle3, pwm_1, pwm_2]

async def connect_device():
    print("Scanning for BLE devices...", file=sys.stderr)
    devices = await BleakScanner.discover(timeout=5.0)
    for d in devices:
        if d.name == TARGET_NAME:
            client = BleakClient(d.address)
            await client.connect()
            if client.is_connected:
                print(f"Connected to {d.address}", file=sys.stderr)
                return client
    print(f"Device '{TARGET_NAME}' not found.", file=sys.stderr)
    return None

async def send_to_peripheral(client, values):
    """ Pack 5 doubles and write (with response). """
    data = struct.pack('<5d', *values)
    try:
        await client.write_gatt_char(CHAR_UUID, data, response=True)
    except Exception as e:
        print("Write failed:", e, file=sys.stderr)

async def ble_task():
    # 1) Start controller thread
    threading.Thread(target=controller_thread, daemon=True).start()

    # 2) Connect
    client = await connect_device()
    if not client:
        return

    # 3) Subscribe to notifications
    def notification_handler(sender, data: bytearray):
        if len(data) == 20:
            flags = struct.unpack_from('<6B', data, 0)
            kre1 = struct.unpack_from('<f', data, 8)[0]
            kre2 = struct.unpack_from('<f', data,12)[0]
            kre3 = struct.unpack_from('<f', data,16)[0]
            print("Flags:", flags, "Angles:", kre1, kre2, kre3)
            with open(DATA_FILENAME, 'a') as f:
                f.write(f"{' '.join(map(str,flags))} {kre1:.3f} {kre2:.3f} {kre3:.3f}\n")
        else:
            print("Unexpected notif length:", len(data), file=sys.stderr)

    await client.start_notify(CHAR_UUID, notification_handler)
    print("Subscribed to notifications.", file=sys.stderr)

    # 4) Main send loop (~50 Hz)
    try:
        while True:
            vals = joy_stick_to_data(joystick_values)
            await send_to_peripheral(client, vals)
            await asyncio.sleep(0.02)
    finally:
        await client.stop_notify(CHAR_UUID)
        await client.disconnect()
        print("Disconnected.", file=sys.stderr)

if __name__ == "__main__":
    asyncio.run(ble_task())
