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
        self.outputtext = QtWidgets.QLabel("Output")
        hbox2.addWidget(self.outputtext)
        self.output_textbox = QtWidgets.QTextEdit()
        hbox2.addWidget(self.output_textbox)
        set_output_button = QtWidgets.QPushButton("Set")
        hbox2.addWidget(set_output_button)
        set_output_button.clicked.connect(self.set_output)

    @Slot()
    def set_output(self):
        self.output = self.output_textbox

    def refresh_ports(self):
        for x in range(len(list_resources())):
            port = ArduinoDevice.get_identification(list_resources()[x])
            self.portcombobox.addItem(port)


def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
