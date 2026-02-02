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
    parser.add_argument(
        "--timeout-ms",
        type=int,
        default=5000,
        help="VISA timeout in milliseconds.",
    )
    parser.add_argument(
        "--baud-rate",
        type=int,
        default=115200,
        help="Serial baud rate (ASRL only).",
    )
    parser.add_argument(
        "--data-bits",
        type=int,
        default=8,
        choices=[7, 8],
        help="Serial data bits (ASRL only).",
    )
    parser.add_argument(
        "--parity",
        choices=["none", "odd", "even"],
        default="none",
        help="Serial parity (ASRL only).",
    )
    parser.add_argument(
        "--stop-bits",
        choices=["1", "1.5", "2"],
        default="1",
        help="Serial stop bits (ASRL only).",
    )
    parser.add_argument(
        "--read-term",
        default="\\n",
        help="Read termination string (ASRL only). Use empty for None.",
    )
    parser.add_argument(
        "--write-term",
        default="\\n",
        help="Write termination string (ASRL only). Use empty for None.",
    )
    parser.add_argument(
        "--no-idn",
        action="store_true",
        help="Skip the *IDN? query.",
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

    parity_map = {
        "none": visa.constants.Parity.none,
        "odd": visa.constants.Parity.odd,
        "even": visa.constants.Parity.even,
    }
    stop_bits_map = {
        "1": visa.constants.StopBits.one,
        "1.5": visa.constants.StopBits.one_and_a_half,
        "2": visa.constants.StopBits.two,
    }
    read_term = None if args.read_term == "" else args.read_term
    write_term = None if args.write_term == "" else args.write_term
    serial_settings = {
        "baud_rate": args.baud_rate,
        "data_bits": args.data_bits,
        "parity": parity_map[args.parity],
        "stop_bits": stop_bits_map[args.stop_bits],
        "read_termination": read_term,
        "write_termination": write_term,
    }
    psu = RigolDP900(
        args.resource,
        RigolDP900.loglevel.INFO,
        timeout_ms=args.timeout_ms,
        serial_settings=serial_settings,
    )
    if not args.no_idn:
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
