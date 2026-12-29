import argparse
import csv
import datetime
from decimal import Decimal

from matplotlib import ticker
import matplotlib.pyplot as plt


def axis_limits(values, include_zero=True):
    """Leave 5% headroom at the measured extremes, even after a counter reset."""
    low = min(values, default=0)
    high = max(values, default=0)
    if include_zero:
        low = min(low, 0)
        high = max(high, 0)
    if low == high == 0:
        return 0, 1
    return low - abs(low) * 0.05, high + abs(high) * 0.05


def main():
    argparser = argparse.ArgumentParser()
    argparser.set_defaults(cmd=lambda: None, cmd_args=lambda x: [])
    argparser.add_argument('path', type=str, metavar="PATH")

    args = argparser.parse_args()

    with open(args.path, 'r', newline='') as csvfile:
        plot(csv.reader(csvfile))
    plt.show()


def plot(entries):
    date_series = []
    voltage_series = []
    current_series = []
    energy_series = []
    charge_series = []

    energy_start = None
    charge_start = None
    first_date = None

    next(entries, None)
    for entry in entries:
        dt = datetime.datetime.strptime(entry[0], "%Y-%m-%d %H:%M:%S")
        if first_date is None:
            first_date = dt

        time_sec = (dt - first_date).total_seconds() / 60 / 60
        date_series.append(time_sec)

        voltage = float(entry[1])
        current = float(entry[2])
        # Subtract the CSV decimals exactly at the Wh/kWh boundary.
        energy = Decimal(entry[4])
        charge = float(entry[5])

        if energy_start is None:
            energy_start = energy
        if charge_start is None:
            charge_start = charge

        voltage_series.append(voltage)
        current_series.append(current)
        energy_series.append(float(energy - energy_start))
        charge_series.append(charge - charge_start)

    energy_unit = "Wh"
    if max(energy_series, default=0) >= 10_000:
        energy_series = [value / 1000 for value in energy_series]
        energy_unit = "kWh"

    fig, (ax1_current, ax2_energy) = plt.subplots(2, 1)
    fig.set_size_inches(8.5, 7)

    ax1_current.grid(True)
    ax1_current.set_xlabel("Time [h]", color='black')
    ax1_voltage = ax1_current.twinx()

    # Voltage
    ax1_voltage.plot(date_series, voltage_series, color='green')
    ax1_voltage.yaxis.set_major_formatter(ticker.FormatStrFormatter('%g V'))
    ax1_voltage.set_ylim(axis_limits(voltage_series, include_zero=False))
    ax1_voltage.set_ylabel("Voltage", color='green')
    # ax1_voltage.tick_params(axis='y', labelcolor='green')

    # Current
    ax1_current.plot(date_series, current_series, color='red')
    ax1_current.yaxis.set_major_formatter(ticker.FormatStrFormatter('%g A'))
    ax1_current.set_ylim(axis_limits(current_series))
    ax1_current.set_ylabel("Current", color='red')
    # ax1_current.tick_params(axis='y', labelcolor='red')

    ax2_energy.grid(True)
    ax2_charge = ax2_energy.twinx()

    # Energy
    ax2_energy.plot(date_series, energy_series, color='orange')
    ax2_energy.set_ylim(axis_limits(energy_series))
    ax2_energy.set_ylabel(f"Energy [{energy_unit}]", color='orange')
    # ax2_energy.tick_params(axis='y', labelcolor='orange')

    # Charge
    ax2_charge.plot(date_series, charge_series, color='red')
    ax2_charge.set_ylim(axis_limits(charge_series))
    ax2_charge.set_ylabel("Charge [Ah]", color='red')
    # ax2_charge.tick_params(axis='y', labelcolor='red')


if __name__ == "__main__":
    main()
