import logging
import pyvisa as visa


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

    def __init__(self, resource, loglevel=logging.INFO):
        self.logger = _get_logger(self.__class__.__name__, loglevel)

        try:
            resources = visa.ResourceManager('@py')
            self.device = resources.open_resource(resource)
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
        self.send_command("*IDN?")
        fullreading = self.read_response()
        readinglines = fullreading.splitlines()
        if readinglines:
            self.logger.info(f"PSU information: {readinglines[0]}")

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
