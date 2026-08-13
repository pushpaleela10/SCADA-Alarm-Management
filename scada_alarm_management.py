import time
import random
import json
import requests

from collections import defaultdict, deque


SHEET_URL = "https://script.google.com/macros/s/AKfycbydj73EIyVm6NDs4ODsH7wsqhDu2tMOBjrJ7PfITf5QIK-ITZTO35toVeJxcMwKNn6qsA/exec"


class Alarm:
    def __init__(self, name, priority):
        self.name = name
        self.priority = priority
        self.state = "CLEAR"


def send_to_google_sheet(alarm_name, priority, state):
    payload = {
        "alarm_name": alarm_name,
        "priority": priority,
        "state": state
    }
    try:
        r = requests.post(
            SHEET_URL,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        print("Sheet:", r.text)
    except Exception as e:
        print("Sheet error:", e)


alarms = {
    "Main_Breaker": Alarm("Main_Breaker", "CRITICAL"),
    "Pump_1_Low_Volt": Alarm("Pump_1_Low_Volt", "HIGH"),
    "Fan_1_Low_Volt": Alarm("Fan_1_Low_Volt", "HIGH"),
    "Sensor_Temp": Alarm("Sensor_Temp", "LOW")
}


suppression_rules = {
    "Main_Breaker": ["Pump_1_Low_Volt", "Fan_1_Low_Volt"]
}


state_changes = defaultdict(deque)
debounce_block = {}

MAX_CHANGES = 3
TIME_WINDOW = 1
BLOCK_TIME = 10


def generate_alarm_events():
    events = []

    
    if random.random() < 0.5:
        events.append(("Sensor_Temp", random.choice(["ACTIVE", "CLEAR"])))

    
    if random.random() < 0.2:
        events.append(("Main_Breaker", "TRIPPED"))
        for child in suppression_rules["Main_Breaker"]:
            events.append((child, "ACTIVE"))

    return events


def is_debounced(alarm_name):
    now = time.time()

    if alarm_name in debounce_block and now < debounce_block[alarm_name]:
        return True

    changes = state_changes[alarm_name]
    changes.append(now)

    while changes and now - changes[0] > TIME_WINDOW:
        changes.popleft()

    if len(changes) > MAX_CHANGES:
        debounce_block[alarm_name] = now + BLOCK_TIME
        print(f"[DEBOUNCED] {alarm_name}")
        return True

    return False


def is_suppressed(alarm_name):
    for parent, children in suppression_rules.items():
        if alarm_name in children and alarms[parent].state == "TRIPPED":
            return True
    return False


print("\n--- SCADA Alarm Management Started ---\n")

while True:
    events = generate_alarm_events()

    for alarm_name, new_state in events:
        alarm = alarms[alarm_name]

        if is_debounced(alarm_name):
            continue

        if is_suppressed(alarm_name):
            print(f"[SUPPRESSED] {alarm_name}")
            continue

        if alarm.state != new_state:
            alarm.state = new_state
            print(f"[{alarm.priority}] {alarm.name} → {alarm.state}")
            send_to_google_sheet(alarm.name, alarm.priority, alarm.state)

    time.sleep(1)