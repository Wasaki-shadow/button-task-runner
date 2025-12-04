"""
Button Task Runner - Host
Listens for button press events from ESP32 over serial connection
and executes PS scripts.

"""

import serial
import serial.tools.list_ports
import subprocess
import os
import sys
import time
from pathlib import Path


BAUD_RATE = 115200
TIMEOUT = 1 

SCRIPTS_DIR = Path(__file__).parent / "scripts"

BUTTON_ACTIONS = {
    "BUTTON_1_PRESSED": "open_notepad.ps1",
    "BUTTON_2_PRESSED": "open_discord.ps1",
    "BUTTON_3_PRESSED": "open_terminal.ps1",
}

def find_esp32_port():

    ports = serial.tools.list_ports.comports()
    
    print("Scanning for ESP32...")
    print("-" * 40)
    
    for port in ports:
        print(f"Found: {port.device} - {port.description}")
        
        if any(chip in port.description.upper() for chip in ["CP210", "USB SERIAL", "USB-SERIAL"]):
            print(f" Likely ESP32 device!")
            return port.device
    
    print("-" * 40)
    return None

def run_powershell_script(script_name):

    script_path = SCRIPTS_DIR / script_name
    
    if not script_path.exists():
        print(f"  [ERROR] Script not found: {script_path}")
        return False
    
    try:
        print(f"  [RUNNING] {script_name}")
        
        result = subprocess.run(
            ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(script_path)],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print(f"  [SUCCESS] Script completed")
            if result.stdout.strip():
                print(f"  [OUTPUT] {result.stdout.strip()}")
        else:
            print(f"  [ERROR] Script failed with code {result.returncode}")
            if result.stderr.strip():
                print(f"  [STDERR] {result.stderr.strip()}")
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print(f"  [ERROR] Script timed out after 30 seconds")
        return False
    except Exception as e:
        print(f"  [ERROR] Failed to run script: {e}")
        return False


def handle_message(message):
    message = message.strip()
    if not message:
        return
    
    if message in BUTTON_ACTIONS:
        script = BUTTON_ACTIONS[message]
        print(f"\n[BUTTON] {message}")
        run_powershell_script(script)
    
    elif message == "DEVICE_READY":
        print("\n[DEVICE] ESP32 connected and ready!")
    
    else:
        print(f"[ESP32] {message}")

def main():

    print("=" * 50)
    print("Button Task Runner - Host Listener")
    print("=" * 50)
    
    if not SCRIPTS_DIR.exists():
        print(f"\n[WARNING] Scripts directory not found: {SCRIPTS_DIR}")
        print("Creating scripts directory...")
        SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    
    port = find_esp32_port()
    
    print(f"\nConnecting to {port} at {BAUD_RATE} baud...")
    
    try:
        ser = serial.Serial(port, BAUD_RATE, timeout=TIMEOUT)
        print("[CONNECTED] Serial connection established")
        print("\nListening for button presses... (Ctrl+C to exit)\n")
        print("-" * 50)
        
        while True:
            try:
                if ser.in_waiting > 0:
                    line = ser.readline().decode('utf-8', errors='ignore')
                    handle_message(line)
            except serial.SerialException as e:
                print(f"\n[ERROR] Serial connection lost: {e}")
                time.sleep(2)   
    except KeyboardInterrupt:
        print("\n\n[EXIT] Stopped by user")
        
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("[CLOSED] Serial connection closed")


if __name__ == "__main__":
    main()
