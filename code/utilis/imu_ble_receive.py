import asyncio
import struct
from bleak import BleakScanner, BleakClient

# Custom Service and Characteristic UUIDs (same as in Arduino code)
CUSTOM_SERVICE_UUID = "12345678-1234-5678-1234-56789abcdef0"
CUSTOM_CHAR_UUID = "abcdefab-cdef-1234-5678-1234567890ab"
DEVICE_NAME = "nRF52840_Sense"  # The advertised device name

def notification_handler(sender, data):
    """
    Callback function called when a notification is received.
    'sender' is the characteristic handle, and 'data' is a bytearray.
    """
    # Check that the received data is 16 bytes (4 floats)
    if len(data) == 16:
        # Unpack 4 floats (little-endian format)
        floats = struct.unpack('<ffff', data)
        print(f"Received floats: {floats}")
    else:
        print(f"Unexpected data length ({len(data)} bytes) received.")

async def run():
    print("Scanning for BLE devices...")
    devices = await BleakScanner.discover()
    target = None

    for d in devices:
        if d.name and DEVICE_NAME in d.name:
            target = d
            break

    if target is None:
        print("Could not find device with name:", DEVICE_NAME)
        return

    print("Found device:", target)

    async with BleakClient(target.address) as client:
        print("Connected to:", target.address)
        # Start receiving notifications from the custom characteristic.
        await client.start_notify(CUSTOM_CHAR_UUID, notification_handler)
        print("Subscribed for notifications. Press Ctrl+C to exit.")

        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("Stopping notifications...")

        await client.stop_notify(CUSTOM_CHAR_UUID)
        print("Disconnected.")

if __name__ == "__main__":
    asyncio.run(run())
