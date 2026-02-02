import logging
import pyvisa as visa
from pyvisa import errors as visa_errors


def _get_logger(name, level):
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setLevel(level)
        formatter = logging.Formatter(
            "%(asctime)s %(name)-12s %(levelname)-8s %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


class _RigolDP900:

    def __init__(self, resource, loglevel=logging.INFO, timeout_ms=5000, serial_settings=None):
        self.logger = _get_logger(self.__class__.__name__, loglevel)

        try:
            resources = visa.ResourceManager('@py')
            self.device = resources.open_resource(resource)
            self.device.timeout = timeout_ms
            if resource.upper().startswith("ASRL"):
                settings = serial_settings or {}
                self.device.baud_rate = settings.get("baud_rate", 115200)
                self.device.data_bits = settings.get("data_bits", 8)
                self.device.stop_bits = settings.get("stop_bits", visa.constants.StopBits.one)
                self.device.parity = settings.get("parity", visa.constants.Parity.none)
                read_term = settings.get("read_termination", "\n")
                write_term = settings.get("write_termination", "\n")
                if read_term is not None:
                    self.device.read_termination = read_term
                if write_term is not None:
                    self.device.write_termination = write_term
        except visa.Error as error:
            self.logger.critical(error.description)
            raise

    def send_command(self, command):
        self.logger.debug(f"Sent command: {command}")
        self.device.write(command)

    def read_response(self):
        buffer = self.device.read_raw()
        self.logger.debug(f"Got response: {buffer}")
        return buffer

    def query_command(self, command):
        buffer = self.device.query(command)
        filtered_buffer = buffer.replace("\n", "\\n")
        self.logger.debug(f"Query sent: {command}, got: {filtered_buffer}")
        return buffer

    class loglevel:
        INFO = logging.INFO
        WARNING = logging.WARNING
        ERROR = logging.ERROR
        CRITICAL = logging.CRITICAL
        DEBUG = logging.DEBUG

    def print_info(self):
        try:
            response = self.query_command("*IDN?")
        except visa_errors.VisaIOError as exc:
            self.logger.warning(f"*IDN? query failed: {exc}")
            return
        response = response.strip()
        if response:
            self.logger.info(f"PSU information: {response}")

    def set_voltage(self, channel=1, voltage=0):
        self.send_command(f":SOUR{channel}:VOLT {voltage}")
        self.logger.info(f"CH{channel} voltage set to {voltage} V")

    def output_state(self, channel=1, state=1):
        state_str = "ON" if state else "OFF"
        self.send_command(f":OUTP CH{channel},{state_str}")
        self.logger.info(f"CH{channel} output set to {state_str}")

    def close(self):
        self.device.close()
        self.logger.info("Closed USB session to power supply")


class RigolDP900(_RigolDP900):
    pass


class RigolDP932A(_RigolDP900):
    pass


class RigolDP932U(_RigolDP900):
    pass
