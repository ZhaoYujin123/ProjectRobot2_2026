# ProjectRobot2_2026

A Tiny:bit Pro robot displays a different digit for each of three enrolled faces.
The K210 handles detection and matching. The micro:bit reads the result over UART
and drives its 5 x 5 LED matrix. The last exercise adds a SHA-256 log on the SD card.

## Run the three demonstrations

| Demo | micro:bit script | K210 script | What to watch |
| --- | --- | --- | --- |
| 1. Digits | [display_numbers.py](task1/microbit/display_numbers.py) | None required | A cycles 1, 2, 3. B resets to 1. |
| 2. Recognition | [face_numbers.py](task2/microbit/face_numbers.py) | [main.py](task2/k210/main.py) | IDs 0, 1 and 2 produce digits 1, 2 and 3. |
| 3. Hash log | Keep the script from demo 2 | [main.py](task3/k210/main.py) | The screen shows an eight-character prefix for each saved digest. |

1. Back up the SD card and preserve the existing firmware and model directories.
   The camera requires the Yahboom K210 environment with the KPU and ybserial modules.
   Check for the three model files listed below.
2. Load the relevant MicroPython script onto the micro:bit. For demos 2 and 3,
   copy **one** camera script to `/sd/main.py` and restart the K210.
   The micro:bit uses 115200 baud, 8N1, TX on P1 and RX on P2.
3. When READY appears, present one face and press K1 once. Hold still until
   the camera recognizes the face. Clear the view for at least 1.2 seconds
   before repeating. Use three faces in a fresh session. The display mapping
   covers only the first three IDs.
4. Present each face again. Watch the ID on the camera and the digit on the
   micro:bit. An unmatched face gives X. An empty view clears the display.
5. In demo 3, check the newest `P5Hnnn.TXT` on the card. Compare each prefix
   with the first eight characters of the corresponding 64-character digest.

### Model paths on the K210

- `/sd/KPU/yolo_face_detect/face_detect_320x240.kmodel`
- `/sd/KPU/face_recognization/ld5.kmodel`
- `/sd/KPU/face_recognization/feature_extraction.kmodel`

### What the hash means

The camera compares reference features in RAM. After a match, it hashes one
observed feature vector per ID per session. A later capture can yield a different
digest for the same person. Restarting clears the enrollment list. The SD card
retains the log. Keep recordings and logs separate from the source repository.
A digest can still be linkable to a recording, so treat the log as private.

## Review the work

- [User stories and acceptance criteria](docs/backlog.md)
- [Iteration review and evidence](docs/iterations.md)
- Run `python -m unittest discover -s tests -v` with Python 3 on a computer.
  The tests simulate inputs and use synthetic data. Camera accuracy, wiring
  and the physical display must be checked on the robot.

The camera code adapts Yahboom's [Tiny:bit Pro example](https://www.yahboom.net/study/Tinybit-Pro/7724)
(`k210/2.8_face_recog.py`). The micro:bit receiver follows the Yahboom K210 serial protocol.
