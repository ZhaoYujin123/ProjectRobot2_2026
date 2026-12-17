# Zhao Yujin | IoT project portfolio

I start with a result I can see. If the robot behaves differently from what I expect, I check one part at a time.

## 1. Face recognition and LED display

**Question.** Can someone read the result without standing close to the camera screen?

I tested the LED digits with the buttons first. I then adapted Yahboom’s camera example and wrote a micro:bit receiver. It displays a digit when the camera sends a matching ID.

| Camera ID | Expected digit | Digit in the recording |
| --- | --- | --- |
| 0 | 1 | 1 |
| 1 | 2 | 2 |
| 2 | 3 | 3 |

All three pairs agreed. I also checked that each short code on the screen matched the start of the saved hash. The recordings and face data are kept out of this portfolio.

**What I learned.** A blank display can mean that the camera sees no face. A dash means the receiver has no recent valid message. Showing these states separately helps me decide what to check next.

[LED receiver](../task2/microbit/face_numbers.py) · [Camera and log](../task3/k210/main.py) · [Six software tests](../tests/test_robot.py)

## 2. Driving a square path

**Question.** How can a robot repeat the same movement four times?

I tested straight movement and turns separately. In the square path program, the robot moves forward for one second, pauses, turns right for 0.65 seconds and pauses again. A loop repeats these steps four times.

**What I would improve.** I would mark the starting point on the floor and measure how far the robot finishes from it in three trials. That would help me choose a better turning time.

[Square path program](https://github.com/ZhaoYujin123/202483890035_ZhaoYujin_Project4_Robot/blob/main/square_path.py) · [My CV](CV.md)
