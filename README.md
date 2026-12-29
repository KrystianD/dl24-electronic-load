dl24-electronic-load
=====

Python library and CLI tools for DL24 electronic load device.

## Installation

It is recommended to set a virtual Python environment up before installing packages.

```shell
virtualenv env
source env/bin/activate

pip install -U git+https://github.com/KrystianD/dl24-electronic-load
```

## DL24 management

`tools.manage` module is used to send commands to the DL24 device over serial port link.

### Usage

```shell
# Read settings and measurements
dl24-manage -p /dev/ttyUSB0 read
dl24-manage -p tcp:192.168.1.100:5555 read

# Set the parameters up and start
dl24-manage -p /dev/ttyUSB0 set-current 10
dl24-manage -p /dev/ttyUSB0 set-voltage-cutoff 10.7
dl24-manage -p /dev/ttyUSB0 enable
```

### Supported commands

| Command                        | Description                                |
|--------------------------------|--------------------------------------------|
| `set-current <amps>`           | set discharging current                    |
| `set-voltage-cutoff <voltage>` | set voltage at which discharging will stop |
| `set-timer <seconds>`          | set maximum discharging time               |
| `enable`                       | enable discharger                          |
| `disable`                      | disable discharger                         |
| `reset`                        | reset cumulative statistics                |
| `read -f [text,json]`          | read current settings and measurements     |

### Example

```shell
$ dl24-manage -p /dev/ttyUSB0 read -f json
{
  "enabled": true,
  "voltage": 11.809,
  "current": 9.999,
  "energy": 19.841,
  "charge": 238.5,
  "time": "01:59:03",
  "temperature": 35,
  "current_limit": 10.0,
  "voltage_cutoff": 10.7,
  "timer": "00:00:00"
}
```

## DL24 monitoring

`tools.monitor` module displays real-time discharging data and can save discharging charts.

### Usage

```shell
# View real time measurements
dl24-monitor -p /dev/ttyUSB0
dl24-monitor -p tcp:192.168.1.100:5555

# View real time measurements and save to test.csv file
dl24-monitor -p /dev/ttyUSB0 -o test.csv
dl24-monitor -p /dev/ttyUSB0 -o test.csv --append
```

### Example

```
$ dl24-monitor -p /dev/ttyUSB0
12.06 V | 10.00 A | 120.67 W |  91.30 Wh |  7.51 Ah | 0d 00:45:05 | 37 °C
```

## Charts plotting

`dl24-plotter` plots charts from the CSV file saved by `dl24-monitor`.
Each vertical axis scales to the recorded peak with 5% headroom.
Charge and energy are measured from the first sample. Energy is shown in Wh
until the peak reaches 10 kWh, then in kWh for the entire chart.

#### Usage

```shell
dl24-plotter test.csv
```

#### Example

The example below predates autoscaling. Its energy axis now uses Wh.

![Plotter example](.docs/plotter_example.png)
