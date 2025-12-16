import numpy as np
from utilis import ble_connect_and_send as bc



async def main():
    
    #joystick = ps4.controller_init()
    # Connect to the BLE device
    client = await bc.connect_device()
    if not client:
        return

    try:
        # Continuously send data
        while True:
            #print(ps4.get_joystick_values(joystick))
            values = [7, 6, 5, 4, 3]
            values2 = [9,10,0,0,0]
            await bc.send_to_peripheral(client, values,values2)
            await bc.asyncio.sleep(0)  # Send data every 1 second
    except KeyboardInterrupt:
        print("Program interrupted by user.")
    finally:
        await client.disconnect()
        print("Disconnected from BLE device.")

if __name__ == "__main__":
    bc.asyncio.run(main())