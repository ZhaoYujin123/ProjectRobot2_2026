# Project 5, Task 2. Run on the K210 as /sd/main.py.
# Adapted from Yahboom Tiny:bit Pro, k210/2.8_face_recog.py.
# https://www.yahboom.net/study/Tinybit-Pro/7724
# Keep face features in RAM only. One visible face at a time.
import sensor, image, time, lcd
import gc
from maix import KPU
from maix import GPIO
from fpioa_manager import fm
from board import board_info

from modules import ybserial

serial = ybserial()

lcd.init()
sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)
sensor.skip_frames(time = 100)

feature_img = image.Image(size=(64,64), copy_to_fb=False)
feature_img.pix_to_ai()

FACE_PIC_SIZE = 64
dst_point =[(int(38.2946 * FACE_PIC_SIZE / 112), int(51.6963 * FACE_PIC_SIZE / 112)),
            (int(73.5318 * FACE_PIC_SIZE / 112), int(51.5014 * FACE_PIC_SIZE / 112)),
            (int(56.0252 * FACE_PIC_SIZE / 112), int(71.7366 * FACE_PIC_SIZE / 112)),
            (int(41.5493 * FACE_PIC_SIZE / 112), int(92.3655 * FACE_PIC_SIZE / 112)),
            (int(70.7299 * FACE_PIC_SIZE / 112), int(92.2041 * FACE_PIC_SIZE / 112)) ]

anchor = (0.1075, 0.126875, 0.126875, 0.175, 0.1465625, 0.2246875, 0.1953125, 0.25375, 0.2440625, 0.351875, 0.341875, 0.4721875, 0.5078125, 0.6696875, 0.8984375, 1.099687, 2.129062, 2.425937)
kpu = KPU()
kpu.load_kmodel("/sd/KPU/yolo_face_detect/face_detect_320x240.kmodel")
kpu.init_yolo2(anchor, anchor_num=9, img_w=320, img_h=240, net_w=320 , net_h=240 ,layer_w=10 ,layer_h=8, threshold=0.7, nms_value=0.2, classes=1)

ld5_kpu = KPU()
print("ready load model")
ld5_kpu.load_kmodel("/sd/KPU/face_recognization/ld5.kmodel")

fea_kpu = KPU()
print("ready load model")
fea_kpu.load_kmodel("/sd/KPU/face_recognization/feature_extraction.kmodel")


THRESHOLD = 80.5
record_ftrs = []
requested = False
locked = False
empty_since = None

# The interrupt only signals a request. Never sleep inside the callback.
def request_enrollment(*args):
    global requested
    if not locked:
        requested = True

fm.register(board_info.BOOT_KEY, fm.fpioa.GPIOHS0)
key_gpio = GPIO(GPIO.GPIOHS0, GPIO.IN)
key_gpio.irq(request_enrollment, GPIO.IRQ_RISING, GPIO.WAKEUP_NOT_SUPPORT)


def extend_box(x, y, w, h, scale):
    x1_t = x - scale*w
    x2_t = x + w + scale*w
    y1_t = y - scale*h
    y2_t = y + h + scale*h
    x1 = int(x1_t) if x1_t>1 else 1
    x2 = int(x2_t) if x2_t<320 else 319
    y1 = int(y1_t) if y1_t>1 else 1
    y2 = int(y2_t) if y2_t<240 else 239
    cut_img_w = x2-x1+1
    cut_img_h = y2-y1+1
    return x1, y1, cut_img_w, cut_img_h

def extract_feature(img, l):
    x1, y1, cut_img_w, cut_img_h= extend_box(l[0], l[1], l[2], l[3], scale=0)
    face_cut = img.cut(x1, y1, cut_img_w, cut_img_h)
    face_cut_128 = face_cut.resize(128, 128)
    face_cut_128.pix_to_ai()
    out = ld5_kpu.run_with_output(face_cut_128, getlist=True)
    face_key_point = []
    for j in range(5):
        x = int(KPU.sigmoid(out[2 * j])*cut_img_w + x1)
        y = int(KPU.sigmoid(out[2 * j + 1])*cut_img_h + y1)
        face_key_point.append((x,y))
    T = image.get_affine_transform(face_key_point, dst_point)
    image.warp_affine_ai(img, feature_img, T)
    feature = fea_kpu.run_with_output(feature_img, get_feature = True)
    return feature


def identify(feature):
    best_id = -1
    best_score = THRESHOLD
    for j in range(len(record_ftrs)):
        score = kpu.feature_compare(record_ftrs[j], feature)
        if score > best_score:
            best_id, best_score = j, score
    return best_id, best_score


while True:
    gc.collect()
    img = sensor.snapshot()
    kpu.run_with_output(img)
    faces = kpu.regionlayer_yolo2()
    now = time.ticks_ms()
    enroll = requested
    requested = False
    label = "ID: --"
    message = "#"
    if not len(faces):
        if empty_since is None:
            empty_since = now
        if time.ticks_diff(now, empty_since) >= 1200:
            locked = False
        hint = "Wait for READY" if locked else "READY - show face"
    elif len(faces) > 1:
        empty_since = None
        hint = "One face only"
        message = "$08N,#"
    else:
        empty_since = None
        rect = faces[0]
        feature = extract_feature(img, rect)
        idx, score = identify(feature)
        # One enrollment per visit. Also reject a known face after re-entry.
        if enroll and not locked and idx < 0 and len(record_ftrs) < 100:
            locked = True
            requested = False
            record_ftrs.append(feature)
            hint = "Saved - hold still"
        elif locked:
            hint = "Next: clear view"
        elif idx >= 0:
            hint = "Recognized"
        else:
            hint = "K1 to register"
        if idx >= 0:
            color = (0, 255, 0)
            label = "ID: %d" % idx
            message = "$08Y%02d,#" % idx
        else:
            color = (255, 255, 255)
            message = "$08N,#"
        img.draw_rectangle(rect[0], rect[1], rect[2], rect[3], color=color)
        del feature
    if message != "#":
        time.sleep_ms(5)
    serial.send(message)
    img.draw_string(2, 2, "Saved: %d" % len(record_ftrs), color=(255, 255, 0), scale=2)
    img.draw_string(2, 188, label, color=(0, 255, 255), scale=2)
    img.draw_string(2, 212, hint, color=(255, 170, 0), scale=2)
    lcd.display(img)
