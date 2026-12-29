import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")

from dl24.tools.plotter import __main__ as plotter


class PlotterTest(unittest.TestCase):
    def plot(self, *samples):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.csv"
            with path.open("w") as csvfile:
                csvfile.write("date,voltage,current,power,energy,charge,temp,time_seconds,time_str\n")
                for i, (v, a, wh, ah) in enumerate(samples):
                    csvfile.write(f"2022-05-10 10:00:{i:02d},{v},{a},0,{wh},{ah},25,{i},0d 00:00:{i:02d}\n")
            with patch("sys.argv", ["dl24-plotter", str(path)]), patch.object(plotter.plt, "show"):
                plotter.main()

        fig = plotter.plt.gcf()
        self.addCleanup(plotter.plt.close, fig)
        fig.canvas.draw()
        return {axis.get_ylabel(): axis for axis in fig.axes}

    def test_small_discharge(self):
        axes = self.plot((4.2, 0.25, 12000, 10), (3.7, 0.1, 12000.08, 10.02))
        for label, peak in [("Voltage", 4.2), ("Current", 0.25),
                            ("Charge [Ah]", 0.02), ("Energy [Wh]", 0.08)]:
            low, high = axes[label].get_ylim()
            self.assertAlmostEqual(high, peak * 1.05)
            if label == "Voltage":
                self.assertLess(low, 3.7)
            else:
                self.assertEqual(low, 0)
            labels = [tick.get_text() for tick in axes[label].get_yticklabels()]
            self.assertEqual(len(set(labels)), len(labels))

    def test_limits_use_peaks_and_units_use_energy_since_start(self):
        axes = self.plot((49, 30, 100, 2), (46, 25, 10099.99, 90), (45, 0, 0, 0))
        self.assertAlmostEqual(axes["Voltage"].get_ylim()[1], 49 * 1.05)
        self.assertAlmostEqual(axes["Current"].get_ylim()[1], 30 * 1.05)
        self.assertAlmostEqual(axes["Charge [Ah]"].get_ylim()[1], 88 * 1.05)
        energy = axes["Energy [Wh]"]
        self.assertAlmostEqual(energy.get_ylim()[1], 9999.99 * 1.05)
        self.assertLessEqual(energy.get_ylim()[0], -100)

    def test_kwh_from_ten_kwh(self):
        axes = self.plot((12, 5, 6384.01, 1), (11, 0, 16384.01, 800))
        energy = axes["Energy [kWh]"]
        self.assertEqual(list(energy.lines[0].get_ydata()), [0, 10])
        self.assertAlmostEqual(energy.get_ylim()[1], 10.5)

    def test_single_zero_sample(self):
        axes = self.plot((0, 0, 300, 25))
        for axis in axes.values():
            low, high = axis.get_ylim()
            self.assertEqual(low, 0)
            self.assertGreater(high, 0)
