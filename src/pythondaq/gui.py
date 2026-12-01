"""Graphical User Interface

This module allows the user to run the diode experiment via a Graphical User Interface, which is the most user friendly.
More explanation on how the GUI works follows in the docstring of the class
"""

import csv
import sys

import pyqtgraph as pg
from PySide6 import QtWidgets
from PySide6.QtCore import Slot

from pythondaq.arduino_device import list_resources
from pythondaq.diode_experiment import DiodeExperiment

pg.setConfigOption("background", "w")
pg.setConfigOption("foreground", "k")


class UserInterface(QtWidgets.QMainWindow):
    """Graphical User Interface for Diode experiment

    This class allows the user to run a diode experiment via a Graphical User Interface (GUI).
    The GUI is user friendly, even for those who don't have as much experience with this experiment
    Multiple variables in the GUI are automatically set to run with default settings (start,stop,stepsize,repeat,port)
    For saving, the user is required to manually put in a file name and a directory using the "save measurements" button, where the user will also be notified if the save location is saved by the GUI.
    Additionally, the save checkbox has to be checked in order to actually save these measurements, otherwise only a plot gets made.

    Subclass of QtWidgets, no argument necessary to run, just type gui in the terminal.

    One error appears when the user refreshes ports after disconnecting all devices, as the program then starts to infinitely look for devices.
    So if you wish to disconnect all devices, close the GUI and re-open
    """

    def __init__(self):
        # initialise the parent class
        super().__init__()

        self.file_name = None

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
        self.starttext = QtWidgets.QLabel("Start [V]")
        grid.addWidget(self.starttext, 0, 3)
        self.startdoublespin = QtWidgets.QDoubleSpinBox()
        self.startdoublespin.setMinimum(0)
        self.startdoublespin.setMaximum(3.3)
        self.startdoublespin.setValue(0)
        grid.addWidget(self.startdoublespin, 0, 4)

        # Stop button, doublespin
        self.stoptext = QtWidgets.QLabel("Stop [V]")
        grid.addWidget(self.stoptext, 1, 3)
        self.stopdoublespin = QtWidgets.QDoubleSpinBox()
        self.stopdoublespin.setMinimum(0)
        self.stopdoublespin.setMaximum(3.3)
        self.stopdoublespin.setValue(3.3)
        grid.addWidget(self.stopdoublespin, 1, 4)

        # Stepsize, doublespin
        self.steptext = QtWidgets.QLabel("Stepsize [V]")
        grid.addWidget(self.steptext, 2, 3)
        self.stepdoublespin = QtWidgets.QDoubleSpinBox()
        self.stepdoublespin.setMaximum(3.3)
        self.stepdoublespin.setDecimals(4)
        self.stepdoublespin.setValue(0.0032)
        grid.addWidget(self.stepdoublespin, 2, 4)

        # Output, button to open dialog, textbox to display current directory
        self.outputtext = QtWidgets.QLabel("Current output (.csv)")
        grid.addWidget(self.outputtext, 1, 0)
        self.output_linebox = QtWidgets.QLabel("No save location set")
        grid.addWidget(self.output_linebox, 1, 1)
        self.popup_button = QtWidgets.QPushButton("Set save location")
        grid.addWidget(self.popup_button, 1, 2)
        self.popup_button.clicked.connect(self.popup)

        # Repeat, spinbox
        self.repeattext = QtWidgets.QLabel("Repeat")
        grid.addWidget(self.repeattext, 2, 0)
        self.repeatspinbox = QtWidgets.QSpinBox()
        self.repeatspinbox.setMinimum(1)
        self.repeatspinbox.setValue(3)
        grid.addWidget(self.repeatspinbox, 2, 1)

        # Save, checkbox
        self.save_button = QtWidgets.QCheckBox("Save measurements?")
        grid.addWidget(self.save_button, 2, 2)

        # Scan, pushbutton
        self.scan_button = QtWidgets.QPushButton("Scan")
        grid.addWidget(self.scan_button, 3, 4)
        self.scan_button.clicked.connect(self.scan)

    @Slot()
    def popup(self):
        """Save directory selection popup

        This function allows the user to set the name and location of the file where the measurements will be saved, if desired.
        """
        self.file_name, _ = QtWidgets.QFileDialog.getSaveFileName(
            filter="CSV files (*.csv)"
        )

        self.output_linebox.setText("Save location set!")

    def refresh_ports(self):
        """Ports list refresh

        This function refreshes the list of connected devices. Useful for when the user connects a device after the GUI is opened.
        """
        self.portcombobox.clear()
        self.portcombobox.addItems(list_resources())

    def save_toggle(self):
        """Save measurements

        This function checks if the user desires the measurements to be saved at the location and with the name that was given earlier in the popup window.
        Reads the checkbox "Save measurements?"
        """
        if self.save_button.isChecked():
            # Save the data to this file
            with open(self.file_name, "w", newline="") as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(
                    [
                        "Voltage [V]",
                        "Error Voltage +/-",
                        "Current [A]",
                        "Error Current +/-",
                    ]
                )

                for a, b, c, d in zip(
                    self.L_voltage_AVG, self.L_STD_V, self.L_current_AVG, self.L_STD_I
                ):
                    writer.writerow([a, b, c, d])

        else:
            pass

    def scan(self):
        """Running the experiment

        This function allows the user to initiate the diode experiment via the "Scan" button, using the current values displayed on the screen.
        Clicking scan will run the experiment with the default, optimal values (the current stepsize is the smallest stepsize)
        The graph that used to be empty automatically gets updated, and if the user checked "Save measurements?", the measurements will automatically be saved in the file and at the location that the user gave beforehand.
        """
        self.plot_widget.clear()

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
        self.L_voltage_AVG = measurements[0]
        self.L_current_AVG = measurements[1]
        self.L_STD_V = measurements[2]
        self.L_STD_I = measurements[3]

        self.plot_widget.plot(
            self.L_voltage_AVG, self.L_current_AVG, pen=None, symbolSize=5, symbol="o"
        )
        self.error_bars = pg.ErrorBarItem(
            voltage=self.L_voltage_AVG,
            current=self.L_current_AVG,
            width=2 * self.L_STD_V,
            height=2 * self.L_STD_I,
        )
        self.plot_widget.addItem(self.error_bars)
        self.plot_widget.setLabel("bottom", "Voltage [V]")
        self.plot_widget.setLabel("left", "Current [A]")

        if self.save_button.isChecked():
            self.save_toggle()
        else:
            pass


def main():
    """Terminal command

    This function allows the user to start the gui via a Python terminal (or even another terminal), using the command "gui"
    """
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
