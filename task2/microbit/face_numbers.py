"""Task 2: show K210 face IDs 0, 1 and 2 as digits 1, 2 and 3."""
from microbit import display, pin1, pin2, running_time, sleep, uart

# Tiny:bit Pro UART settings from YahboomTechnology/K210-Module.
# The camera sends $08Y00,# for ID 0, $08N,# for no match,
# and a single # when the camera sees no face.
uart.init(baudrate=115200, bits=8, parity=None, stop=1, tx=pin1, rx=pin2)
symbols = {b"$08Y00,": "1", b"$08Y01,": "2", b"$08Y02,": "3",
           b"$08N,": "X", b"": ""}
frame = b""
shown = "-"
display.show(shown)
last_packet = running_time()

while True:
    data = uart.read(32) if uart.any() else None
    if data:
        for value in data:
            if value == 36:  # A new dollar sign restarts a partial packet.
                frame = b"$"
            elif value == 35:  # End of packet.
                if frame in symbols:
                    last_packet = running_time()
                    symbol = symbols[frame]
                    if symbol != shown:
                        if symbol:
                            display.show(symbol)
                        else:
                            display.clear()
                        shown = symbol
                frame = b""
            elif value != 10 and value != 13:
                # Bound memory use even if the stream is interrupted.
                if len(frame) < 8:
                    frame += bytes([value])
    if running_time() - last_packet > 1500 and shown != "-":
        shown = "-"
        display.show(shown)
        frame = b""
    sleep(10)
