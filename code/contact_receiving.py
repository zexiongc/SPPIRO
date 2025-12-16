import asyncio
import struct
from bleak import BleakScanner, BleakClient
import matplotlib.pyplot as plt
import numpy as np

# BLE settings
CHAR_UUID = "abcdefab-cdef-1234-5678-1234567890ab"

# Global sensor booleans for the visualization (default values)
sensor_bool_values = [True, False, True]

# ---------------------------
# Sensor Visualization Setup
# ---------------------------
# Define 3 positions forming an equilateral triangle:
positions = [(-0.5, 0), (0.5, 0), (0, np.sqrt(3)/2)]
on_color0 = 'green'
on_color1 = 'blue'
on_color2 = 'yellow'
off_color = 'dimgray'

plt.ion()
fig, ax = plt.subplots()
ax.set_xlim(-1, 1)
ax.set_ylim(-0.5, np.sqrt(3)/2 + 0.5)
ax.set_aspect('equal')
ax.axis('off')
ax.set_facecolor('black')
radius = 0.3
circles = []
for i, pos in enumerate(positions):
    # Initialize circle color based on sensor_bool_values
    color = off_color if sensor_bool_values[i] else off_color
    circle = plt.Circle(pos, radius, color=color)
    ax.add_patch(circle)
    circles.append(circle)
plt.show(block=False)

def update_circles():
    """Update circle colors based on the global sensor_bool_values."""
    for i, circle in enumerate(circles):
        if i == 0:
            circle.set_color(on_color0 if sensor_bool_values[i] else off_color)
        if  i ==1:
            circle.set_color(on_color1 if sensor_bool_values[i] else off_color)
        if i == 2:
            circle.set_color(on_color2 if sensor_bool_values[i] else off_color)

    
    fig.canvas.draw_idle()

# ---------------------------
# TCP Server (Receiver)
# ---------------------------
async def handle_tcp(reader, writer):
    """Handle incoming TCP connection; read 3 bytes and update the sensor display."""
    try:
        data = await reader.readexactly(3)  # Expect exactly 3 bytes
        bool_values = struct.unpack("3B", data)
        new_bools = [bool(val) for val in bool_values]
        print("TCP server received booleans:", new_bools)
        global sensor_bool_values
        sensor_bool_values = new_bools
        update_circles()
    except Exception as e:
        print("TCP server error:", e)
    finally:
        writer.close()
        await writer.wait_closed()

async def start_tcp_server():
    server = await asyncio.start_server(handle_tcp, '127.0.0.1', 8888)
    addr = server.sockets[0].getsockname()
    print("TCP server listening on", addr)
    async with server:
        await server.serve_forever()

# ---------------------------
# TCP Client (Sender) for BLE notifications
# ---------------------------
async def send_to_tcp(data: bytearray):
    """Send the given data to the TCP server at localhost:8888."""
    try:
        reader, writer = await asyncio.open_connection('127.0.0.1', 8888)
        writer.write(data)
        await writer.drain()
        writer.close()
        await writer.wait_closed()
    except Exception as e:
        print("TCP send error:", e)

# ---------------------------
# BLE Client
# ---------------------------
def notification_handler(sender: int, data: bytearray):
    """Callback for BLE notifications: verify data length, then forward via TCP."""
    if len(data) != 3:
        print("Unexpected BLE packet size:", len(data))
        return
    bool_values = struct.unpack("3B", data)
    bools = [bool(val) for val in bool_values]
    print("Received BLE booleans:", bools)
    # Forward the raw data (3 bytes) to the TCP server
    asyncio.create_task(send_to_tcp(data))

async def run_ble_client():
    print("Scanning for BLE device 'nRF52840_Sense'...")
    device = await BleakScanner.find_device_by_name("nRF52840_Sense")
    if not device:
        print("BLE device not found!")
        return
    async with BleakClient(device) as client:
        print("Connected to", device.address)
        await client.start_notify(CHAR_UUID, notification_handler)
        print("BLE notifications started.")
        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            await client.stop_notify(CHAR_UUID)

# ---------------------------
# Matplotlib Update Loop
# ---------------------------
async def plt_update_loop():
    """Periodically call plt.pause() to keep the plot responsive."""
    while True:
        plt.pause(0.1)
        await asyncio.sleep(0.1)

# ---------------------------
# Main: Run all tasks concurrently
# ---------------------------
async def main():
    tcp_server_task = asyncio.create_task(start_tcp_server())
    ble_task = asyncio.create_task(run_ble_client())
    plot_task = asyncio.create_task(plt_update_loop())
    await asyncio.gather(tcp_server_task, ble_task, plot_task)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Program terminated by user.")