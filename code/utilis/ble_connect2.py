import asyncio
import struct
from bleak import BleakScanner, BleakClient
import threading
from utilis import ps4_controller
import numpy as np
from utilis import actuators_length as al
from utilis import actuators_angle as ac
# These must match the peripheral's advertised name / UUIDs
TARGET_NAME = "XIAO BLE"  # The advertised name of your XIAO BLE device
SERVICE_UUID = "12345678-1234-1234-1234-123456789abc"
CHAR_UUID = "87654321-4321-4321-4321-abcdefabcdef"

angle1 = 0
angle2 = 0
angle3 =0

holder_flag =0

def joy_stick_to_data(joysticksValueIn):
    global angle1,angle2,angle3,holder_flag
    #if joysticksValueIn == [0,0,0,0,0,0,0,0,0,0]:
    if joysticksValueIn == [0,0,0,0,0,0,0,0,0]:
        return [0,0,0,1500,1500]
    
    joyx = joysticksValueIn[0]
    joyy = joysticksValueIn[1]
    joyz = joysticksValueIn[2]
    joyRight2  = joysticksValueIn[3]
    butRight1 = joysticksValueIn[4]
    joyLeft2 = joysticksValueIn[5]
    butLeft1 = joysticksValueIn[6]
    long = joysticksValueIn[7]
    short = joysticksValueIn[8]
    # hold = joysticksValueIn[9]

    end_x = np.interp(joyx,[-1,1],[-38,38])
    end_y = np.interp(-joyy,[-1,1],[-40,40])
    end_z = np.interp(joyz,[0,1],[92,25])
    pwm_1 = 0
    pwm_2 = 0

    if butRight1 == 0:
        pwm_1 = np.interp(joyRight2,[-1,1],[1500,1200])
    else:
        pwm_1 = 2000
    
    if butLeft1 ==0:
        pwm_2 = np.interp(joyLeft2,[-1,1],[1500,1200])
    else:
        pwm_2 = 2000

    ac_length = al.constant_curvature([end_x,end_y,end_z])
    ac_angle1 = ac.get_angle(ac_length[0])
    ac_angle2 = ac.get_angle(ac_length[1])
    ac_angle3 = ac.get_angle(ac_length[2])
    print(ac_length)

    if (long== 1):
        angle1 =0 
        angle2 =0
        angle3 =0

        return[0,0,0,pwm_1,pwm_2]
    
    if (short == 1):
        angle1 =200
        angle2=200
        angle3 =200
        return[200,200,200,pwm_1,pwm_2]
    
    # if hold and holder_flag==0 :
    #     holder_flag =1
    #     angle1 = ac_angle1
    #     angle2 = ac_angle2
    #     angle3 = ac_angle3

    # # deactivate holder flag
    # if hold and holder_flag:
    #     holder_flag =0
    
    # # only update angle when holder flag is off
    # if holder_flag ==0:
    #     angle1 = ac_angle1
    #     angle2 = ac_angle2
    #     angle3 = ac_angle3


    return [ac_angle1,ac_angle2,ac_angle3,pwm_1,pwm_2]

def ble_thread():
    async def ble_task():
        client = await connect_device()
        if client:
            try:
                while True:
                    # print(ps4_controller.joystick_values)
                    data = joy_stick_to_data(ps4_controller.joystick_values)
                    await send_to_peripheral(client,data)
                    await asyncio.sleep(0)
            except asyncio.CancelledError:
                print("BLE task was cancelled.")
            finally:
                await client.disconnect()
                print("Disconnected from BLE device.")

    asyncio.run(ble_task())
                

async def connect_device():
    """
    Scans for the BLE device and returns a connected client.
    """
    print("Scanning for BLE devices...")
    devices = await BleakScanner.discover(timeout=5.0)
    target_device = None

    # Find the target device
    for d in devices:
        if d.name == TARGET_NAME:
            target_device = d
            break

    if not target_device:
        print(f"Device '{TARGET_NAME}' not found. Check that it's advertising and try again.")
        return None

    print(f"Found target device '{TARGET_NAME}' at {target_device.address}. Connecting...")

    # Connect to the BLE peripheral
    client = BleakClient(target_device)
    await client.connect()

    if not client.is_connected:
        print(f"Failed to connect to {target_device.address}")
        return None

    print(f"Connected to {target_device.address}")
    return client

async def send_to_peripheral(client, values1):
    """
    Sends a list of 5 double values to the BLE peripheral.
    """
    if not client.is_connected:
        print("Client is not connected. Cannot send data.")
        return

    # Prepare the data to send (pack 5 doubles into 40 bytes)
    data_to_write = struct.pack('5d', *values1)
    await client.write_gatt_char(CHAR_UUID, data_to_write)
   

