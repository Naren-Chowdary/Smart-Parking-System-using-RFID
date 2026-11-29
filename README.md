# Smart Parking System Using RFID

A Raspberry Pi 4 coursework prototype that uses RFID tags to assign parking slots, an ultrasonic sensor to detect a vehicle near the gate, and a servo to move the gate. The demonstration tracks 10 teacher spaces and 30 student spaces independently and displays the occupancy totals in the terminal.

![Bench prototype with the Raspberry Pi, breadboard, RFID reader, ultrasonic sensor, and servo](images/bench-prototype.jpg)

## How the prototype works

1. The RC522 reader returns a card ID. The controller checks whether the ID has an active parking record or belongs to a configured group.
2. On entry, the controller assigns the first available slot in the appropriate group. An unknown card or a full group leaves the gate closed.
3. The controller opens the gate and waits for the ultrasonic reading to fall below 20 cm. It waits five seconds after detection and then closes the gate.
4. On a subsequent accepted scan of the same card, the controller uses the exit flow and frees the recorded slot after closing the gate. A three-second filter suppresses consecutive reads of the same card.

Occupancy is held in memory for the running session. The gate sequence uses a proximity reading and a fixed delay. It is a bench demonstration without a vehicle-clearance interlock.

## Hardware and software

| Component | Role in the project |
| --- | --- |
| Raspberry Pi 4 | Runs the Python controller and manages parking state |
| RC522 and RFID tags | Reads identifiers for the local allowlist over SPI |
| HC-SR04 | Measures distance at the gate |
| Servo | Moves the gate under 50 Hz PWM control |

The report's Python listing uses BCM GPIO 23 for TRIG, GPIO 24 for ECHO, and GPIO 18 for the servo signal. Verify the wiring and power for your hardware before connecting it. Bring a standard 5 V HC-SR04 ECHO signal down to a Pi-safe 3.3 V level with appropriate level shifting.

The [Python controller](src/parking_controller.py) comes from the report appendix. The published version corrects malformed quotation marks, reads card IDs from local environment variables, and omits raw IDs from console output. It requires SPI and the `RPi.GPIO` and `mfrc522` Python libraries on a compatible Raspberry Pi setup. Set `PARKING_TEACHER_IDS` and `PARKING_STUDENT_IDS` to comma-separated decimal IDs for your own lab tags before running `python3 src/parking_controller.py` on the Pi.

The slides also contain a C/WiringPi listing that receives card numbers from terminal input. The Python appendix is the version that calls the RFID reader directly.

## Verification and limitations

| Scenario | Evidence available |
| --- | --- |
| Initialization | The project report shows the terminal waiting for a card. |
| Student entry | The report describes an accepted scan, slot assignment, and an increased occupancy count. |
| Repeat scan and exit | The report describes a later scan freeing the assigned slot and updating occupancy. |
| Gate and distance sensor | The report describes servo movement and vehicle detection during the bench demonstration. |
| Published source | The extracted Python passed syntax compilation. The physical setup was unavailable for a fresh test. |

The allowlist checks a card identifier. The recoverable Python listing contains no cryptographic card authentication. It also waits indefinitely for a qualifying vehicle detection, and restarting discards the occupancy records.
