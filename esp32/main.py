from machine import Pin
import time


BUTTON_PINS = {
    1: 13,  # Button 1 - Notepad
    2: 12,  # Button 2 - Discord
    3: 27,  # Button 3 - Terminal
}


LED_PIN = 2


DEBOUNCE_MS = 200


LED_FLASH_MS = 100

last_press = {1: 0, 2: 0, 3: 0}

buttons = {}
for btn_num, pin_num in BUTTON_PINS.items():
    buttons[btn_num] = Pin(pin_num, Pin.IN, Pin.PULL_UP)


led = Pin(LED_PIN, Pin.OUT)
led.value(0)

def flash_led(duration_ms=LED_FLASH_MS):

    led.value(1)
    time.sleep_ms(duration_ms)
    led.value(0)

def is_debounced(button_num):
    current_time = time.ticks_ms()
    time_since_last = time.ticks_diff(current_time, last_press[button_num])
    
    if time_since_last > DEBOUNCE_MS:
        last_press[button_num] = current_time
        return True
    return False

def send_button_event(button_num):
    identifier = f"BUTTON_{button_num}_PRESSED"
    print(identifier)

def check_buttons():
    for btn_num, btn_pin in buttons.items():
        if btn_pin.value() == 0:
            if is_debounced(btn_num):
                flash_led()
                send_button_event(btn_num)

def startup_sequence():
    for _ in range(3):
        led.value(1)
        time.sleep_ms(100)
        led.value(0)
        time.sleep_ms(100)


def main():
    startup_sequence()
    
    print("DEVICE_READY")
    print("Physical Button Task Runner")
    print("Monitoring 3 buttons on GPIO: 13, 12, 27")
    print("-" * 40)
    
    while True:
        check_buttons()
        time.sleep_ms(10)


if __name__ == "__main__":
    main()
