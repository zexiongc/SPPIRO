# # import asyncio
# # import struct
# # import sys
# # from bleak import BleakScanner, BleakClient
# # import threading
# # from utilis import ps4_controller
# # import numpy as np
# # from utilis import actuators_length as al
# # from utilis import actuators_angle as ac

# # # These must match the peripheral's advertised name / UUIDs
# # TARGET_NAME = "XIAO BLE"  # The advertised name of your XIAO BLE device
# # SERVICE_UUID = "12345678-1234-1234-1234-123456789abc"
# # CHAR_UUID = "87654321-4321-4321-4321-abcdefabcdef"

# # angle1 = 0
# # angle2 = 0
# # angle3 = 0
# # high_flag = 0

# # def joy_stick_to_data(joysticksValueIn):
# #     global angle1, angle2, angle3, high_flag
# #     if joysticksValueIn == [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]:
# #         return [0, 0, 0, 1500, 1500]
    
# #     # Unpack joystick values (adjust according to your needs)
# #     anchor1_e, anchor1_c, anchor2_e, anchor2_c, high_v, low_v, \
# #         cross_up, cross_down, cross_left, cross_right, O_butt, X_butt, z = joysticksValueIn 

# #     pwm_1 = 0
# #     pwm_2 = 0

# #     if high_v == 1 and high_flag == 0:
# #         high_flag = 1
# #     if low_v == 1 and high_flag == 1:
# #         high_flag = 0

# #     if high_flag == 1:
# #         if anchor1_c == 0:
# #             pwm_1 = np.interp(anchor1_e, [-1, 1], [1500, 1900])
# #         else:
# #             pwm_1 = 1100
# #         if anchor2_c == 0:
# #             pwm_2 = np.interp(anchor2_e, [-1, 1], [1500, 1900])
# #         else:
# #             pwm_2 = 1100
# #     else:
# #         if anchor1_c == 0:
# #             pwm_1 = np.interp(anchor1_e, [-1, 1], [1500, 1700])
# #         else:
# #             pwm_1 = 1300
# #         if anchor2_c == 0:
# #             pwm_2 = np.interp(anchor2_e, [-1, 1], [1500, 1700])
# #         else:
# #             pwm_2 = 1300

# #     if cross_up == 1 and cross_down == 0:
# #         angle1 = 1
# #     elif cross_up == 0 and cross_down == 1:
# #         angle1 = -1
# #     else:
# #         angle1 = 0
# #     if cross_left == 1 and cross_right == 0:
# #         angle2 = 1
# #     elif cross_left == 0 and cross_right == 1:
# #         angle2 = -1
# #     else:
# #         angle2 = 0
# #     if O_butt == 1 and X_butt == 0:
# #         angle3 = 1
# #     elif O_butt == 0 and X_butt == 1:
# #         angle3 = -1
# #     else:
# #         angle3 = 0

# #     if z > 0.8:
# #         angle1 = angle2 = angle3 = 1
# #     if z < -0.8:
# #         angle1 = angle2 = angle3 = -1

# #     return [angle1, angle2, angle3, pwm_1, pwm_2]

# # async def connect_device():
# #     print("Scanning for BLE devices...", file=sys.stderr)
# #     devices = await BleakScanner.discover(timeout=5.0)
# #     target_device = None
# #     for d in devices:
# #         if d.name == TARGET_NAME:
# #             target_device = d
# #             break
# #     if not target_device:
# #         print(f"Device '{TARGET_NAME}' not found. Check that it's advertising and try again.", file=sys.stderr)
# #         return None
# #     print(f"Found target device '{TARGET_NAME}' at {target_device.address}. Connecting...", file=sys.stderr)
# #     client = BleakClient(target_device)
# #     await client.connect()
# #     if not client.is_connected:
# #         print(f"Failed to connect to {target_device.address}", file=sys.stderr)
# #         return None
# #     print(f"Connected to {target_device.address}", file=sys.stderr)
# #     return client

# # async def send_to_peripheral(client, values1):
# #     if not client.is_connected:
# #         print("Client is not connected. Cannot send data.", file=sys.stderr)
# #         return
# #     # Pack 5 doubles into 40 bytes (adjust if needed)
# #     data_to_write = struct.pack('5d', *values1)
# #     await client.write_gatt_char(CHAR_UUID, data_to_write)

# # def ble_thread():
# #     async def ble_task():
# #         client = await connect_device()
# #         if client:
# #             # Define the notification handler for receiving data.
# #             # Only the print output of 4 values is used for pipe communication.
# #             def notification_handler(sender, data):
# #                 try:
# #                     if len(data) == 40:
# #                         values = struct.unpack('5d', data)
# #                         print(*values[:4])
# #                         sys.stdout.flush()
# #                     else:
# #                         print("Notification received with unexpected length:", len(data), file=sys.stderr)
# #                 except Exception as e:
# #                     print("Error unpacking notification:", e, file=sys.stderr)
# #             try:
# #                 await client.start_notify(CHAR_UUID, notification_handler)
# #                 print("Started notifications on", CHAR_UUID, file=sys.stderr)
# #                 while True:
# #                     data = joy_stick_to_data(ps4_controller.joystick_values)
# #                     print("Sending data:", data, file=sys.stderr)  # Debug print
# #                     await send_to_peripheral(client, data)
# #                     await asyncio.sleep(0.1)  # Adjust send frequency as needed.
# #             except asyncio.CancelledError:
# #                 print("BLE task was cancelled.", file=sys.stderr)
# #             finally:
# #                 await client.disconnect()
# #                 print("Disconnected from BLE device.", file=sys.stderr)
# #     asyncio.run(ble_task())


# import asyncio
# import struct
# import sys
# import socket
# from bleak import BleakScanner, BleakClient
# import threading
# from utilis import ps4_controller
# import numpy as np
# from utilis import actuators_length as al
# from utilis import actuators_angle as ac

# # These must match the peripheral's advertised name / UUIDs
# TARGET_NAME = "XIAO BLE"  # The advertised name of your XIAO BLE device
# SERVICE_UUID = "12345678-1234-1234-1234-123456789abc"
# CHAR_UUID = "87654321-4321-4321-4321-abcdefabcdef"
# DATA_FILENAME = "data_log.txt"  # File to log received data
# angle1 = 0
# angle2 = 0
# angle3 = 0
# high_flag = 0

# # Configure the TCP connection parameters
# TCP_HOST = "127.0.0.1"  # pcc.py should be listening on this host
# TCP_PORT = 65432

# def joy_stick_to_data(joysticksValueIn):
#     global angle1, angle2, angle3, high_flag
#     if joysticksValueIn == [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]:
#         return [0, 0, 0, 1500, 1500]
    
#     # Unpack joystick values (adjust according to your needs)
#     anchor1_e, anchor1_c, anchor2_e, anchor2_c, high_v, low_v, \
#         cross_up, cross_down, cross_left, cross_right, O_butt, X_butt, z = joysticksValueIn 
#     # print(anchor1_e)

#     pwm_1 = 0
#     pwm_2 = 0

#     if high_v == 1 and high_flag == 0:
#         high_flag = 1
#     if low_v == 1 and high_flag == 1:
#         high_flag = 0

#     if high_flag == 1:
#         if anchor1_c == 0:
#             pwm_1 = np.interp(anchor1_e, [-1, 1], [1500, 1000])
#         else:
#             pwm_1 = 2000
#         if anchor2_c == 0:
#             pwm_2 = np.interp(anchor2_e, [-1, 1], [1500, 1000])
#         else:
#             pwm_2 = 2000
#     else:
#         if anchor1_c == 0:
#             pwm_1 = np.interp(anchor1_e, [-1, 1], [1500, 1300])
#         else:
#             pwm_1 = 1800
#         if anchor2_c == 0:
#             pwm_2 = np.interp(anchor2_e, [-1, 1], [1500, 1300])
#         else:
#             pwm_2 = 1800

#     if cross_up == 1 and cross_down == 0:
#         angle1 = 1
#     elif cross_up == 0 and cross_down == 1:
#         angle1 = -1
#     else:
#         angle1 = 0
#     if cross_left == 1 and cross_right == 0:
#         angle2 = 1
#     elif cross_left == 0 and cross_right == 1:
#         angle2 = -1
#     else:
#         angle2 = 0
#     if O_butt == 1 and X_butt == 0:
#         angle3 = 1
#     elif O_butt == 0 and X_butt == 1:
#         angle3 = -1
#     else:
#         angle3 = 0

#     if z > 0.8:
#         angle1 = angle2 = angle3 = 1
#     if z < -0.8:
#         angle1 = angle2 = angle3 = -1

#     return [angle1, angle2, angle3, pwm_1, pwm_2]

# async def connect_device():
#     print("Scanning for BLE devices...", file=sys.stderr)
#     devices = await BleakScanner.discover(timeout=5.0)
#     target_device = None
#     for d in devices:
#         if d.name == TARGET_NAME:
#             target_device = d
#             break
#     if not target_device:
#         print(f"Device '{TARGET_NAME}' not found. Check that it's advertising and try again.", file=sys.stderr)
#         return None
#     print(f"Found target device '{TARGET_NAME}' at {target_device.address}. Connecting...", file=sys.stderr)
#     client = BleakClient(target_device)
#     await client.connect()
#     if not client.is_connected:
#         print(f"Failed to connect to {target_device.address}", file=sys.stderr)
#         return None
#     print(f"Connected to {target_device.address}", file=sys.stderr)
#     return client

# async def send_to_peripheral(client, values1):
#     if not client.is_connected:
#         print("Client is not connected. Cannot send data.", file=sys.stderr)
#         return
#     # Pack 5 doubles into 40 bytes (adjust if needed)
#     data_to_write = struct.pack('5d', *values1)
#     await client.write_gatt_char(CHAR_UUID, data_to_write)

# async def ble_task():
#     client = await connect_device()
#     if not client:
#         return

#     def notification_handler(sender: int, data: bytearray):
#         try:
#             if len(data) == 8 + 3*4:  # 8 bools + 3 floats = 20 bytes
#                 unpacked = struct.unpack('<8B3f', data)
#                 bools  = unpacked[:8]
#                 angles = unpacked[8:]
#                 line = ' '.join(str(b) for b in bools) + ' ' + ' '.join(f"{a:.3f}" for a in angles) + '\n'
#                 with open(DATA_FILENAME, 'a') as f:
#                     f.write(line)
#                 print(f"Logged: {line.strip()}", file=sys.stderr)
#             else:
#                 print(f"Unexpected notification length: {len(data)}", file=sys.stderr)
#         except Exception as e:
#             print(f"Error handling notification: {e}", file=sys.stderr)

#     await client.start_notify(CHAR_UUID, notification_handler)
#     print("Subscribed to notifications.", file=sys.stderr)

#     try:
#         while True:
#             cmd = joy_stick_to_data(ps4_controller.joystick_values)
#             await send_to_peripheral(client, cmd)
#             await asyncio.sleep(0.1)
#     except asyncio.CancelledError:
#         pass
#     finally:
#         await client.stop_notify(CHAR_UUID)
#         await client.disconnect()
#         print("Disconnected.", file=sys.stderr)

# if __name__ == '__main__':
#     asyncio.run(ble_task())


import asyncio
import struct
import sys
from bleak import BleakScanner, BleakClient
from utilis import ps4_controller
import numpy as np
from utilis import actuators_length as al
from utilis import actuators_angle as ac

# BLE peripheral identifiers
TARGET_NAME = "XIAO BLE"
SERVICE_UUID = "12345678-1234-1234-1234-123456789abc"
CHAR_UUID    = "87654321-4321-4321-4321-abcdefabcdef"
DATA_FILENAME = "data_log.txt"

# Joystick state
angle1 = angle2 = angle3 = 0
high_flag = 0

def joy_stick_to_data(joysticksValueIn):
    global angle1, angle2, angle3, high_flag
    # ... existing PS4-to-command mapping ...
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
    if client.is_connected:
        data = struct.pack('5d', *values)
        await client.write_gatt_char(CHAR_UUID, data)

async def ble_task():
    client = await connect_device()
    if not client:
        return

    def notification_handler(sender: int, data: bytearray):
        length = len(data)
        try:
            if length == 20:
                # 6 bytes of contact flags
                flags = struct.unpack_from('<6B', data, 0)
                # 3 floats for angles at offsets 6, 10, 14
                kre1 = struct.unpack_from('<f', data, 6)[0]
                kre2 = struct.unpack_from('<f', data, 10)[0]
                kre3 = struct.unpack_from('<f', data, 14)[0]
                # Format line: 6 flags + 3 angles
                line = ' '.join(str(b) for b in flags) + ' ' + \
                       f"{kre1:.3f} {kre2:.3f} {kre3:.3f}"
                with open(DATA_FILENAME, 'a') as f:
                    f.write(line)
                print(f"Logged: {line.strip()}", file=sys.stderr)
            else:
                print(f"Unexpected data length: {length}", file=sys.stderr)
        except Exception as e:
            print(f"Error in notification handler: {e}", file=sys.stderr)

    await client.start_notify(CHAR_UUID, notification_handler)
    print("Subscribed to notifications.", file=sys.stderr)
    try:
        # keep listening indefinitely
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass
    finally:
        await client.stop_notify(CHAR_UUID)
        await client.disconnect()
        print("Disconnected.", file=sys.stderr)

if __name__ == '__main__':
    asyncio.run(ble_task())
