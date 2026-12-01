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

        # create horizontal layouts
        # 4 hboxes as I have 8 variables spread over 2 lines
        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)
        hbox2 = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox2)
        hbox3 = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox3)
        hbox4 = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox4)

        # Ports button, lijst aan elementen, refreshen met knop
        self.porttext = QtWidgets.QLabel("Ports")
        hbox.addWidget(self.porttext)
        self.portcombobox = QtWidgets.QComboBox()
        hbox.addWidget(self.portcombobox)
        set_port_button = QtWidgets.QPushButton("Refresh ports")
        hbox.addWidget(set_port_button)
        set_port_button.clicked.connect(self.refresh_ports)

        # Start button, doublespin
        self.starttext = QtWidgets.QLabel("Start")
        hbox.addWidget(self.starttext)
        self.startdoublespin = QtWidgets.QDoubleSpinBox()
        self.startdoublespin.setMinimum(0)
        hbox.addWidget(self.startdoublespin)

        # Stop button, doublespin
        self.stoptext = QtWidgets.QLabel("Stop")
        hbox2.addWidget(self.stoptext)
        self.stopdoublespin = QtWidgets.QDoubleSpinBox()
        self.stopdoublespin.setMaximum(3.3)
        hbox2.addWidget(self.stopdoublespin)

        # Stepsize, doublespin
        self.steptext = QtWidgets.QLabel("Stepsize")
        hbox3.addWidget(self.steptext)
        self.stepdoublespin = QtWidgets.QDoubleSpinBox()
        self.stepdoublespin.setMaximum(3.3)
        hbox3.addWidget(self.stepdoublespin)

        # Output, text box with save button, save button could be removed as new file name would be read when measurements start
        self.outputtext = QtWidgets.QLabel("Output (.csv)")
        hbox2.addWidget(self.outputtext)
        self.output_linebox = QtWidgets.QLineEdit()
        hbox2.addWidget(self.output_linebox)
        set_output_button = QtWidgets.QPushButton("Set")
        hbox2.addWidget(set_output_button)
        set_output_button.clicked.connect(self.set_output)

        # Repeat, spinbox
        self.repeattext = QtWidgets.QLabel("Repeat")
        hbox3.addWidget(self.repeattext)
        self.repeatspinbox = QtWidgets.QSpinBox()
        self.repeatspinbox.setMinimum(0)
        hbox3.addWidget(self.repeatspinbox)

        # Save?, boolean trigger, default to true
        self.save = "Save"
        self.save_button = QtWidgets.QPushButton(f"{self.save} (click to toggle)")
        hbox3.addWidget(self.save_button)
        self.save_button.clicked.connect(self.save_toggle)

        self.scan_button = QtWidgets.QPushButton("Scan")
        hbox3.addWidget(self.scan_button)
        self.scan_button.clicked.connect(self.scan)

    @Slot()
    def set_output(self):
        self.output = self.output_linebox

    def refresh_ports(self):
        for x in range(len(list_resources())):
            port = ArduinoDevice.get_identification(list_resources()[x])
            self.portcombobox.addItem(port)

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

        # data zit verstopt achter errorbars door hoge concentratie punten
        plt.scatter(L_voltage_AVG, L_current_AVG, label="Data", s=10, alpha=0.7)
        plt.legend()
        plt.show()


def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
