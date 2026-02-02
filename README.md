# Rigol DP900 Python Control

Minimal Python scripts to control a Rigol DP900 series power supply over USB using
PyVISA.

## Setup

```powershell
python -m pip install -r requirements.txt
```

## List resources

```powershell
python test_dp900.py --list
```

## Set voltages

```powershell
python test_dp900.py --resource "USB0::0x1AB1::0x0E11::DP9XXXXXXXX::INSTR" --ch1 5.0 --ch2 3.3 --ch3 1.8 --output-on
```
