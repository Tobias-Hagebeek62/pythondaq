import csv
import math as mt
import sys

import matplotlib.pyplot as plt
import numpy as np
import pyqtgraph as pg
from PySide6 import QtWidgets
from PySide6.QtCore import Slot

from pythondaq.arduino_device import list_resources
from pythondaq.diode_experiment import ArduinoDevice, DiodeExperiment, list_resources

pg.setConfigOption("background", "w")
pg.setConfigOption("foreground", "k")


class UserInterface(QtWidgets.QMainWindow):
    def __init__(self):
        # initialise the parent class
        super().__init__()

        # create central widget
        # set central widget
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)

        # create vertical layout
        # set layout of central widget as vertical layout
        vbox = QtWidgets.QVBoxLayout()
        central_widget.setLayout(vbox)

        # create textbox
        self.plot_widget = pg.PlotWidget()
        vbox.addWidget(self.plot_widget)

        # create grid which gives a way sharper look
        # using grid.addWidget(widget, row, column)
        grid = QtWidgets.QGridLayout()
        vbox.addLayout(grid)

        # Ports button, lijst aan elementen, refreshen met knop
        self.porttext = QtWidgets.QLabel("Ports")
        grid.addWidget(self.porttext, 0, 0)
        self.portcombobox = QtWidgets.QComboBox()
        self.portcombobox.addItems(list_resources())
        grid.addWidget(self.portcombobox, 0, 1)
        set_port_button = QtWidgets.QPushButton("Refresh ports")
        grid.addWidget(set_port_button, 0, 2)
        set_port_button.clicked.connect(self.refresh_ports)

        # Start button, doublespin
        self.starttext = QtWidgets.QLabel("Start")
        grid.addWidget(self.starttext, 0, 3)
        self.startdoublespin = QtWidgets.QDoubleSpinBox()
        self.startdoublespin.setMinimum(0)
        self.startdoublespin.setMaximum(3.3)
        self.startdoublespin.setValue(0)
        grid.addWidget(self.startdoublespin, 0, 4)

        # Stop button, doublespin
        self.stoptext = QtWidgets.QLabel("Stop")
        grid.addWidget(self.stoptext, 1, 3)
        self.stopdoublespin = QtWidgets.QDoubleSpinBox()
        self.stopdoublespin.setMinimum(0)
        self.stopdoublespin.setMaximum(3.3)
        self.stopdoublespin.setValue(3.3)
        grid.addWidget(self.stopdoublespin, 1, 4)

        # Stepsize, doublespin
        self.steptext = QtWidgets.QLabel("Stepsize")
        grid.addWidget(self.steptext, 2, 3)
        self.stepdoublespin = QtWidgets.QDoubleSpinBox()
        self.stepdoublespin.setMaximum(3.3)
        self.stepdoublespin.setDecimals(4)
        self.stepdoublespin.setValue(0.0032)
        grid.addWidget(self.stepdoublespin, 2, 4)

        # Output, text box with save button, save button could be removed as new file name would be read when measurements start
        self.outputtext = QtWidgets.QLabel("Output (.csv)")
        grid.addWidget(self.outputtext, 1, 0)
        self.output_linebox = QtWidgets.QLineEdit()
        grid.addWidget(self.output_linebox, 1, 1)
        set_output_button = QtWidgets.QPushButton("Set")
        grid.addWidget(set_output_button, 1, 2)
        set_output_button.clicked.connect(self.set_output)

        # Repeat, spinbox
        self.repeattext = QtWidgets.QLabel("Repeat")
        grid.addWidget(self.repeattext, 2, 0)
        self.repeatspinbox = QtWidgets.QSpinBox()
        self.repeatspinbox.setMinimum(1)
        grid.addWidget(self.repeatspinbox, 2, 1)

        # Save?, boolean trigger, default to true
        self.save = "Save"
        self.save_button = QtWidgets.QPushButton(f"{self.save} (click to toggle)")
        grid.addWidget(self.save_button, 2, 2)
        self.save_button.clicked.connect(self.save_toggle)

        self.scan_button = QtWidgets.QPushButton("Scan")
        grid.addWidget(self.scan_button, 3, 4)
        self.scan_button.clicked.connect(self.scan)

    @Slot()
    def set_output(self):
        self.output = self.output_linebox

    def refresh_ports(self):
        self.portcombobox.addItems(list_resources())

    def save_toggle(self):
        """Hard coded toggle for save or not save the measurements. There is probably a widget for this, but this works as well"""
        if self.save == "Save":
            self.save = "Don't save"

        else:
            self.save = "Save"

        self.save_button.setText(f"{self.save} (click to toggle)")

    def scan(self):
        selected_port = self.portcombobox.currentText()
        start = self.startdoublespin.value()
        stop = self.stopdoublespin.value()
        step = self.stepdoublespin.value()
        repeat = self.repeatspinbox.value()
        selected_device = DiodeExperiment(port=selected_port)
        measurements = selected_device.scan(
            start=start, stop=stop, repeat=repeat, stepsize=step
        )

        # copied from run_experiment
        L_voltage_AVG = measurements[0]
        L_current_AVG = measurements[1]
        L_STD_V = measurements[2]
        L_STD_I = measurements[3]

        plt.errorbar(
            L_voltage_AVG,
            L_current_AVG,
            xerr=L_STD_V,
            yerr=L_STD_I,
            label="Errorbars",
            fmt="",
            markersize=0,
        )

        self.plot_widget.plot(
            L_voltage_AVG, L_current_AVG, pen=None, symbolSize=5, symbol="o"
        )
        error_bars = pg.ErrorBarItem(
            voltage=L_voltage_AVG,
            current=L_current_AVG,
            width=2 * L_STD_V,
            height=2 * L_STD_I,
        )
        self.plot_widget.addItem(error_bars)
        self.plot_widget.setLabel("bottom", "Voltage [V]")
        self.plot_widget.setLabel("left", "Current [A]")


def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
