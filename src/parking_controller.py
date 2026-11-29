import os

import RPi.GPIO as GPIO
import time
from mfrc522 import SimpleMFRC522
# ---------------- GPIO SETUP ----------------
TRIG = 23
ECHO = 24
SERVO = 18
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)
GPIO.setup(SERVO, GPIO.OUT)
pwm = GPIO.PWM(SERVO, 50)
pwm.start(0)
# ---------------- RFID ----------------
reader = SimpleMFRC522()
# ---------------- PARKING ----------------
teacher_slots = [0]*10
student_slots = [0]*30
teachers = {int(value) for value in os.getenv("PARKING_TEACHER_IDS", "").split(",") if value.strip()}
students = {int(value) for value in os.getenv("PARKING_STUDENT_IDS", "").split(",") if value.strip()}
parking_record = {}
# ---------------- RFID DEBOUNCE ----------------
last_card = None
last_time = 0
# ---------------- FUNCTIONS ----------------
def show_status():
    t_used = sum(teacher_slots)
    s_used = sum(student_slots)
    print("\nPARKING STATUS")
    print(f"Teacher: {t_used}/10 occupied | {10 - t_used} free")
    print(f"Student: {s_used}/30 occupied | {30 - s_used} free")
def open_gate():
    print("Gate Opening...")
    pwm.ChangeDutyCycle(7)
    time.sleep(1)
def close_gate():
    print("Gate Closing...")
    pwm.ChangeDutyCycle(2)
    time.sleep(1)
def detect_vehicle():
    GPIO.output(TRIG, False)
    time.sleep(0.1)
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)
    start_time = time.time()
    while GPIO.input(ECHO) == 0:
        pulse_start = time.time()
        if time.time() - start_time > 0.02:
            return False
    start_time = time.time()
    while GPIO.input(ECHO) == 1:
        pulse_end = time.time()
        if time.time() - start_time > 0.02:
            return False
    duration = pulse_end - pulse_start
    distance = duration * 17150
    print(" Distance:", round(distance, 2))
    return distance < 20
def assign_slot(slots):
    for i in range(len(slots)):
        if slots[i] == 0:
            slots[i] = 1
            return i + 1
    return -1
def free_slot(slots, index):
    slots[index - 1] = 0
# ---------------- MAIN LOOP ----------------
try:
    show_status()
    while True:
        print("\nWaiting for RFID...")
        id, text = reader.read()
        card = int(id)
        # -------- RFID DEBOUNCE --------
        if card == last_card and (time.time() - last_time < 3):
            continue
        last_card = card
        last_time = time.time()
        print("Card detected")
        time.sleep(1)
        # -------- EXIT --------
        if card in parking_record:
            print("EXIT detected")
            slot_type, slot_index = parking_record[card]
            open_gate()
            print(" Waiting for vehicle to pass...")
            while True:
                if detect_vehicle():
                    print(" Vehicle detected!")
                    time.sleep(5)   #  5 sec delay added
                    break
                time.sleep(0.1)
            close_gate()
            if slot_type == "teacher":
                free_slot(teacher_slots, slot_index)
            else:
                free_slot(student_slots, slot_index)
            del parking_record[card]
            print(f"Slot {slot_index} freed")
            show_status()
        # -------- ENTRY --------
        else:
            print("ENTRY detected")
            if card in teachers:
                slot_index = assign_slot(teacher_slots)
                slot_type = "teacher"
            elif card in students:
                slot_index = assign_slot(student_slots)
                slot_type = "student"
            else:
                print(" Unknown card")
                continue
            if slot_index == -1:
                print(" No slots available!")
                continue
            print(f"{slot_type.upper()} Slot Assigned: {slot_index}")
            open_gate()
            print("Waiting for vehicle to enter...")
            while True:
                if detect_vehicle():
                    print("Vehicle detected!")
                    time.sleep(5)   # 5 sec delay added
                    break
                time.sleep(0.1)
            close_gate()
            parking_record[card] = (slot_type, slot_index)
            show_status()
except KeyboardInterrupt:
    print("\n Program stopped")
    pwm.stop()
    GPIO.cleanup()