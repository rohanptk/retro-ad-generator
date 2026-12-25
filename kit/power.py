"""Where the laptop's power comes from: python kit/power.py -> mains, weak (charger too small) or battery. Heavy tools call gate() and refuse to start on battery."""
import os, subprocess as sp, sys


def state(draining=False):
    """draining=True also looks for a charger that cannot keep up (slower, asks Windows through PowerShell)."""
    if os.environ.get("POWER"): return os.environ["POWER"]   # POWER=battery sends a job to Colab while plugged in
    if sys.platform != "win32": return "mains"   # a Colab machine
    import ctypes
    s = (ctypes.c_ubyte * 12)()                  # SYSTEM_POWER_STATUS: byte 0 is 0 on battery, 1 on a charger, 255 unknown
    if not ctypes.windll.kernel32.GetSystemPowerStatus(s) or s[0] not in (0, 1):
        print("WARNING: cannot read the power state; carrying on as if plugged in", file=sys.stderr); return "mains"
    if s[0] == 0: return "battery"
    if draining:
        r = sp.run(["powershell", "-NoProfile", "-Command", r"(Get-CimInstance -Namespace root\wmi -ClassName BatteryStatus).Discharging"], capture_output=True, text=True)
        if "True" in r.stdout: return "weak"
    return "mains"


def gate():
    if not os.environ.get("HEAVY") and state() == "battery":   # HEAVY is set by scripts/heavy.py, which watches the power itself
        raise SystemExit("STOP: on battery. Run this as: bash scripts/gpu.sh <command>   (it moves the work to Colab)")


if __name__ == "__main__":
    if "gate" in sys.argv: gate()
    else: print(state(True))
