#!/usr/bin/env python3
"""Key or unkey a CM108-based RIM (MAXTRAC-RIM / RIM Lite) over HID GPIO.

Usage: rim_ptt.py on|off [--gpio N] [--dev /dev/hidraw_rim0]

Used by zellostream's ptt_on_command / ptt_off_command. CM108 HID output
report: [report id 0, 0, gpio data, gpio direction, 0]. The Repeater
Builder RIMs wire PTT to GPIO3 (bit 0x04).
"""
import argparse
import os
import sys

p = argparse.ArgumentParser()
p.add_argument("state", choices=["on", "off"])
p.add_argument("--gpio", type=int, default=3)
p.add_argument("--dev", default="/dev/hidraw_rim0")
a = p.parse_args()

bit = 1 << (a.gpio - 1)
report = bytes([0x00, 0x00, bit if a.state == "on" else 0x00, bit, 0x00])
try:
    fd = os.open(a.dev, os.O_WRONLY)
    try:
        os.write(fd, report)
    finally:
        os.close(fd)
except OSError as ex:
    print(f"rim_ptt: {a.dev}: {ex}", file=sys.stderr)
    sys.exit(1)
