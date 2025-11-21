import sys
import os
import time
import json
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QFont
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

from zi_uhf_controller import ZurichUHFController
from motor_control import ScanThread, MotorConnectionThread, MotorHomingThread


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ZI Lock-In Scanning Microscope")
        self.setGeometry(100, 100, 1200, 800)
        self.zi = ZurichUHFController()
        self.scan_thread = None
        self.cbar = None
        self.m1 = None
        self.m2 = None
        self.motors_connected = False
        self.motors_homed = False
        self.motor_widgets = {}
        self.init_ui()
        self.load_defaults()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        left_panel = self.create_left_panel()
        right_panel = self.create_right_panel()

        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(right_panel, 2)
        self.update_button_states()

    def create_left_panel(self):
        left_panel = QWidget()
        layout = QVBoxLayout(left_panel)

        # --- ZI Control Group ---
        zi_group = QGroupBox("Zurich Instruments Control")
        zi_layout = QGridLayout(zi_group)
        self.zi_serial_edit = QLineEdit("dev2614")
        self.zi_connect_btn = QPushButton("Connect")
        self.zi_connect_btn.clicked.connect(self.toggle_zi_connection)
        self.screenshot_btn = QPushButton("Screenshot")
        self.screenshot_btn.clicked.connect(self.take_screenshot)
        self.zi_status_label = QLabel("Status: Disconnected")
        self.zi_status_label.setStyleSheet("color: red;")
        self.demod_selector = QComboBox()
        self.demod_selector.addItems([f"Demodulator {i + 1}" for i in range(8)])
        zi_layout.addWidget(QLabel("Device Serial:"), 0, 0)
        zi_layout.addWidget(self.zi_serial_edit, 0, 1)
        zi_layout.addWidget(self.zi_connect_btn, 0, 2)
        zi_layout.addWidget(QLabel("Read Source:"), 1, 0)
        zi_layout.addWidget(self.demod_selector, 1, 1)
        zi_layout.addWidget(self.screenshot_btn, 0, 3)
        zi_layout.addWidget(self.zi_status_label, 1, 3)
        layout.addWidget(zi_group)

        # --- Motor Parameter Groups ---
        m1_group = QGroupBox("X-Axis Motor (m1)")
        m1_layout = QGridLayout(m1_group)
        self.motor_widgets['m1_serial'] = QLineEdit("27270583")
        self.motor_widgets['m1_start'] = QLineEdit("0")
        self.motor_widgets['m1_end'] = QLineEdit("25")
        self.motor_widgets['m1_step'] = QLineEdit("0.1")
        m1_layout.addWidget(QLabel("Serial:"), 0, 0)
        m1_layout.addWidget(self.motor_widgets['m1_serial'], 0, 1, 1, 5)
        m1_layout.addWidget(QLabel("Start (mm):"), 1, 0)
        m1_layout.addWidget(self.motor_widgets['m1_start'], 1, 1)
        m1_layout.addWidget(QLabel("End (mm):"), 1, 2)
        m1_layout.addWidget(self.motor_widgets['m1_end'], 1, 3)
        m1_layout.addWidget(QLabel("Step (mm):"), 1, 4)
        m1_layout.addWidget(self.motor_widgets['m1_step'], 1, 5)
        layout.addWidget(m1_group)

        m2_group = QGroupBox("Y-Axis Motor (m2)")
        m2_layout = QGridLayout(m2_group)
        self.motor_widgets['m2_serial'] = QLineEdit("27270565")
        self.motor_widgets['m2_start'] = QLineEdit("0")
        self.motor_widgets['m2_end'] = QLineEdit("12.5")
        self.motor_widgets['m2_step'] = QLineEdit("0.1")
        m2_layout.addWidget(QLabel("Serial:"), 0, 0)
        m2_layout.addWidget(self.motor_widgets['m2_serial'], 0, 1, 1, 5)
        m2_layout.addWidget(QLabel("Start (mm):"), 1, 0)
        m2_layout.addWidget(self.motor_widgets['m2_start'], 1, 1)
        m2_layout.addWidget(QLabel("End (mm):"), 1, 2)
        m2_layout.addWidget(self.motor_widgets['m2_end'], 1, 3)
        m2_layout.addWidget(QLabel("Step (mm):"), 1, 4)
        m2_layout.addWidget(self.motor_widgets['m2_step'], 1, 5)
        self.save_defaults_btn = QPushButton("Save as Default")
        self.save_defaults_btn.clicked.connect(self.save_defaults)
        m2_layout.addWidget(self.save_defaults_btn, 2, 0, 1, 6)
        layout.addWidget(m2_group)

        # --- Save Options Group ---
        save_options_group = QGroupBox("Data to Save")
        save_options_layout = QHBoxLayout(save_options_group)
        self.save_checkboxes = {"freq": QCheckBox("Frequency"), "r": QCheckBox("R"), "x": QCheckBox("X"),
                                "y": QCheckBox("Y"), "theta": QCheckBox("Θ"), "pid_error": QCheckBox("PID Error")}
        self.save_checkboxes["freq"].setChecked(True)
        for checkbox in self.save_checkboxes.values():
            save_options_layout.addWidget(checkbox)
        layout.addWidget(save_options_group)

        # --- Scan Control Group ---
        scan_control_group = QGroupBox("Scan Control")
        scan_control_layout = QGridLayout(scan_control_group)
        self.save_folder_edit = QLineEdit(os.path.expanduser("~"))
        self.browse_btn = QPushButton("Browse")
        self.browse_btn.clicked.connect(self.browse_folder)
        self.motor_widgets['delay'] = QLineEdit("0.1")

        self.connect_motors_btn = QPushButton("Connect Motors")
        self.connect_motors_btn.clicked.connect(self.connect_motors)
        self.home_motors_btn = QPushButton("Home Motors")
        self.home_motors_btn.clicked.connect(self.home_motors)
        self.start_scan_btn = QPushButton("START SCAN")
        self.start_scan_btn.setStyleSheet("background-color: lightgreen; font-weight: bold;")
        self.start_scan_btn.clicked.connect(self.start_scan)
        self.stop_scan_btn = QPushButton("STOP SCAN")
        self.stop_scan_btn.setStyleSheet("background-color: salmon; font-weight: bold;")
        self.stop_scan_btn.clicked.connect(self.stop_scan)

        scan_control_layout.addWidget(QLabel("Save Folder:"), 0, 0)
        scan_control_layout.addWidget(self.save_folder_edit, 0, 1, 1, 2)
        scan_control_layout.addWidget(self.browse_btn, 0, 3)
        scan_control_layout.addWidget(QLabel("Move Delay (s):"), 1, 0)
        scan_control_layout.addWidget(self.motor_widgets['delay'], 1, 1)

        scan_control_layout.addWidget(self.start_scan_btn, 2, 0)
        scan_control_layout.addWidget(self.connect_motors_btn, 2, 1)
        scan_control_layout.addWidget(self.home_motors_btn, 2, 2)
        scan_control_layout.addWidget(self.stop_scan_btn, 2, 3)
        layout.addWidget(scan_control_group)

        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)
        layout.addStretch()
        return left_panel

    def create_right_panel(self):
        right_panel = QWidget()
        layout = QVBoxLayout(right_panel)
        plot_group = QGroupBox("Live Frequency Map")
        plot_layout = QVBoxLayout(plot_group)
        self.fig, self.ax = plt.subplots(1, 1)
        self.canvas = FigureCanvas(self.fig)
        self.ax.set_title("Peak Frequency")
        self.ax.set_xlabel("X Position (mm)")
        self.ax.set_ylabel("Y Position (mm)")
        self.fig.tight_layout()
        plot_layout.addWidget(self.canvas)
        layout.addWidget(plot_group, 3)
        log_group = QGroupBox("Log")
        log_layout = QVBoxLayout(log_group)
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setFont(QFont("Consolas", 9))
        log_layout.addWidget(self.log_box)
        layout.addWidget(log_group, 1)
        return right_panel

    def update_plot(self, y_coords, x_coords, data_grid):
        if self.cbar:
            try:
                self.cbar.remove()
            except Exception as e:
                self.log(f"Could not remove cbar: {e}")
            self.cbar = None

        self.ax.clear()
        if x_coords.size > 1 and y_coords.size > 1:
            im = self.ax.imshow(data_grid.T, aspect='auto', origin='lower', cmap='viridis',
                                extent=[x_coords.min(), x_coords.max(), y_coords.min(), y_coords.max()])
            self.cbar = self.fig.colorbar(im, ax=self.ax)
            self.cbar.set_label('Peak Frequency (Hz)')
        elif y_coords.size > 1:
            self.ax.plot(data_grid.flatten(), y_coords)
        else:
            self.ax.plot(x_coords, data_grid.flatten())
        self.ax.set_title("Peak Frequency Map")
        self.ax.set_xlabel("X Position (mm)")
        self.ax.set_ylabel("Y Position (mm)")
        self.fig.tight_layout()
        self.canvas.draw()

    def log(self, message):
        self.log_box.append(f"[{time.strftime('%H:%M:%S')}] {message}")
        self.log_box.verticalScrollBar().setValue(self.log_box.verticalScrollBar().maximum())
        QApplication.processEvents()

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Save Folder")
        if folder:
            self.save_folder_edit.setText(folder)

    def take_screenshot(self):
        save_folder = self.save_folder_edit.text()

        if not os.path.isdir(save_folder):
            QMessageBox.warning(self, "Invalid Path", "Save folder path is invalid.")
            return

        timestamp = time.strftime('%Y%m%d_%H%M%S')
        filename = f"screenshot_{timestamp}.png"
        full_path = os.path.join(save_folder, filename)

        screen = QApplication.primaryScreen()
        if screen:
            pixmap = screen.grabWindow(self.winId())
            success = pixmap.save(full_path, 'PNG')
            if success:
                self.log(f"Screenshot saved: {full_path}")
            else:
                self.log("Failed to save screenshot.")
        else:
            self.log("No screen available to capture.")

    def toggle_zi_connection(self):
        if not self.zi.connected:
            try:
                status = self.zi.connect(self.zi_serial_edit.text())
                self.log(status)
                self.zi_status_label.setText("Status: Connected")
                self.zi_status_label.setStyleSheet("color: green;")
                self.zi_connect_btn.setText("Disconnect")
            except Exception as e:
                self.log(f"Connection Failed: {e}")
                QMessageBox.critical(self, "Connection Error", str(e))
        else:
            self.zi.disconnect()
            self.log("Disconnected from ZI device.")
            self.zi_status_label.setText("Status: Disconnected")
            self.zi_status_label.setStyleSheet("color: red;")
            self.zi_connect_btn.setText("Connect")
        self.update_button_states()

    def save_defaults(self):
        defaults = {key: widget.text() for key, widget in self.motor_widgets.items()}
        try:
            with open("motor_defaults.json", "w") as f:
                json.dump(defaults, f, indent=4)
            self.log("Saved motor and scan parameters as default.")
        except Exception as e:
            self.log(f"Error saving defaults: {e}")

    def load_defaults(self):
        try:
            if os.path.exists("motor_defaults.json"):
                with open("motor_defaults.json", "r") as f:
                    defaults = json.load(f)
                for key, value in defaults.items():
                    if key in self.motor_widgets:
                        self.motor_widgets[key].setText(value)
                self.log("Loaded default motor and scan parameters.")
        except Exception as e:
            self.log(f"Could not load defaults: {e}")

    def connect_motors(self):
        serials = {'m1': self.motor_widgets['m1_serial'].text(), 'm2': self.motor_widgets['m2_serial'].text()}
        self.log("Connecting to motors...")
        self.connect_motors_btn.setEnabled(False)
        self.motor_conn_thread = MotorConnectionThread(serials)
        self.motor_conn_thread.finished_signal.connect(self.on_motors_connected)
        self.motor_conn_thread.log_signal.connect(self.log)
        self.motor_conn_thread.start()

    def on_motors_connected(self, success, motor_objects, message):
        if success:
            self.m1, self.m2 = motor_objects['m1'], motor_objects['m2']
            self.motors_connected = True
            self.log("Motors connected successfully.")
        else:
            self.log(f"Motor connection failed: {message}")
            self.m1, self.m2 = None, None
            self.motors_connected = False
        self.update_button_states()

    def home_motors(self):
        if not self.motors_connected:
            self.log("Cannot home. Motors are not connected.")
            return
        self.log("Homing motors... This may take a moment.")
        self.home_motors_btn.setEnabled(False)
        self.connect_motors_btn.setEnabled(False)
        self.motor_home_thread = MotorHomingThread(self.m1, self.m2)
        self.motor_home_thread.finished_signal.connect(self.on_motors_homed)
        self.motor_home_thread.log_signal.connect(self.log)
        self.motor_home_thread.start()

    def on_motors_homed(self, success, message):
        if success:
            self.motors_homed = True
            self.log("Motors homed successfully.")
        else:
            self.motors_homed = False
            self.log(f"Motor homing failed: {message}")
        self.update_button_states()

    def collect_parameters(self):
        what_to_save = {key: cb.isChecked() for key, cb in self.save_checkboxes.items()}
        what_to_save['demod_index'] = self.demod_selector.currentIndex()
        params = {'motor_params': {'m1': {'start': float(self.motor_widgets['m1_start'].text()),
                                          'end': float(self.motor_widgets['m1_end'].text()),
                                          'step': float(self.motor_widgets['m1_step'].text())},
                                   'm2': {'start': float(self.motor_widgets['m2_start'].text()),
                                          'end': float(self.motor_widgets['m2_end'].text()),
                                          'step': float(self.motor_widgets['m2_step'].text())},
                                   'delay': float(self.motor_widgets['delay'].text())},
                  'what_to_save': what_to_save, 'save_dir': self.save_folder_edit.text()}
        if not os.path.isdir(params['save_dir']):
            raise ValueError("Save folder does not exist.")
        return params

    def start_scan(self):
        if not self.zi.connected:
            QMessageBox.warning(self, "Warning", "ZI device is not connected.")
            return
        if not self.motors_connected:
            QMessageBox.warning(self, "Warning", "Motors are not homed.")
            return
        try:
            params = self.collect_parameters()
        except Exception as e:
            QMessageBox.critical(self, "Parameter Error", f"Invalid input parameter: {e}")
            return

        self.set_controls_for_scan(is_scanning=True)
        self.log("Starting motor scan...")
        self.scan_thread = ScanThread(params['motor_params'], self.m1, self.m2, self.zi, params['what_to_save'],
                                      params['save_dir'])
        self.scan_thread.log_signal.connect(self.log)
        self.scan_thread.progress_signal.connect(self.progress_bar.setValue)
        self.scan_thread.finished_signal.connect(self.on_scan_finished)
        self.scan_thread.plot_update_signal.connect(self.update_plot)
        self.scan_thread.start()

    def stop_scan(self):
        if self.scan_thread and self.scan_thread.isRunning():
            self.scan_thread.stop()
        self.stop_scan_btn.setEnabled(False)

    def on_scan_finished(self):
        self.log("Scan thread has finished.")
        self.progress_bar.setValue(0)
        self.scan_thread = None
        self.update_button_states()

    def update_button_states(self):
        scan_running = bool(self.scan_thread and self.scan_thread.isRunning())
        self.set_controls_for_scan(scan_running)

    def set_controls_for_scan(self, is_scanning):
        self.start_scan_btn.setEnabled(not is_scanning and self.motors_connected)
        self.stop_scan_btn.setEnabled(is_scanning)
        self.connect_motors_btn.setEnabled(not is_scanning and not self.motors_connected)
        self.home_motors_btn.setEnabled(not is_scanning and self.motors_connected)
        self.zi_connect_btn.setEnabled(not is_scanning)
        for widget in list(self.motor_widgets.values()) + [self.demod_selector, self.zi_serial_edit, self.save_defaults_btn]:
            widget.setEnabled(not is_scanning)

    def closeEvent(self, event):
        if self.scan_thread and self.scan_thread.isRunning():
            self.stop_scan()
            self.scan_thread.wait(5000)
        if self.zi.connected:
            self.zi.disconnect()
        if self.m1:
            self.m1.close()
        if self.m2:
            self.m2.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())