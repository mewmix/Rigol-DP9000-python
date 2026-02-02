import argparse
import pyvisa as visa
from Rigol.DP900 import RigolDP900


def list_resources():
    resources = visa.ResourceManager("@py")
    usb_resources = resources.list_resources("USB?*")
    if usb_resources:
        for resource in usb_resources:
            print(resource)
        return
    for resource in resources.list_resources():
        print(resource)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Set DP900 channel voltages over USB (PyVISA)."
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available VISA resources and exit.",
    )
    parser.add_argument(
        "--resource",
        default="USB0::0x1AB1::0x0E11::DP9XXXXXXXX::INSTR",
        help="VISA resource string for the power supply.",
    )
    parser.add_argument("--ch1", type=float, default=1.0, help="CH1 voltage (V).")
    parser.add_argument("--ch2", type=float, default=1.0, help="CH2 voltage (V).")
    parser.add_argument("--ch3", type=float, default=1.0, help="CH3 voltage (V).")
    parser.add_argument(
        "--output-on",
        action="store_true",
        help="Turn outputs on after setting voltages.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if args.list:
        list_resources()
        return

    psu = RigolDP900(args.resource, RigolDP900.loglevel.INFO)
    psu.print_info()
    psu.set_voltage(1, args.ch1)
    psu.set_voltage(2, args.ch2)
    psu.set_voltage(3, args.ch3)

    if args.output_on:
        for channel in (1, 2, 3):
            psu.output_state(channel, 1)

    psu.close()


if __name__ == "__main__":
    main()
