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
        # add textbox to vertical layout
        self.plot_widget = pg.PlotWidget()
        vbox.addWidget(self.plot_widget)

        # create horizontal layouts
        # add horizontal layout to vertical layout
        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)
        hbox2 = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox2)

        # create widgets
        # add widgets to horizontal layout
        clear_button = QtWidgets.QPushButton("Clear")
        hbox.addWidget(clear_button)
        add_text_button = QtWidgets.QPushButton("Add text")
        hbox.addWidget(add_text_button)
        add_text_button2 = QtWidgets.QPushButton("Hello")
        hbox.addWidget(add_text_button2)

        # second horizontal layout, reserved for quitting
        close_button = QtWidgets.QPushButton("Quit")
        hbox2.addWidget(close_button)

        # slots and signals


def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
