"""Display the numbers 1, 2 and 3 on a micro:bit LED matrix."""

from microbit import button_a, button_b, display, sleep

number = 1
display.show(number)

while True:
    if button_a.was_pressed():
        number = 1 if number == 3 else number + 1
        display.show(number)

    if button_b.was_pressed():
        number = 1
        display.show(number)

    sleep(50)
