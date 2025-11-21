# 🔬 Scanning Microscope Control Software
This program provides a graphical user interface (GUI) to control a 2D scanning microscope system. It interfaces with Thorlabs KDC101 motors for X-Y positioning and a Zurich Instruments (ZI) UHF Lock-In Amplifier for data acquisition. The software performs a serpentine (snake) scan pattern and saves the collected data into organized Excel files.

## ⚙️ System Setup & Installation
Follow these steps to set up the control software on a new computer.

### Step 1: Install Python
If the computer does not already have Python, you must install it first.
1. Go to the official Python website: [python.org/downloads/]()
2. Download the latest stable version of Python (e.g., Python 3.11 or newer).
3. Run the installer. Crucially, on the first screen of the installer, check the box that says "Add Python to PATH". This is a critical step.
4. Complete the installation with the default settings.

### Step 2: Install Thorlabs Kinesis Drivers
The motion controller requires the official Thorlabs software suite to be installed.
1. Go to the Thorlabs Kinesis software page: [thorlabs.com/software/Kinesis]()
2. Download the latest version of the Kinesis software (usually the 64-bit version).
3. Install the software in its default location (C:\Program Files\Thorlabs\Kinesis). The program relies on this specific path to find the necessary driver files (DLLs).

### Step 3: Set Up the Project Folder
1. Create a new folder for the project on your computer (e.g., C:\Users\YourUser\Documents\ScanSoftware).
2. Copy all the Python script files (main.py, motor_control.py, zi_uhf_controller.py) into this new folder.

### Step 4: Create a Python Virtual Environment
Using a virtual environment is highly recommended to keep project dependencies isolated.
1. Open a Windows Terminal or PowerShell.
2. Navigate to your project folder using the cd command.
#### PowerShell
    cd C:\Users\YourUser\Documents\ScanSoftware
3. Create the virtual environment. We'll name it myenv.
#### PowerShell
    python -m venv myenv
4. Activate the environment. You must do this every time you open a new terminal to work on this project.
#### PowerShell
    .\myenv\Scripts\activate
After running this, your terminal prompt should change to show (myenv) at the beginning.

### Step 5: Install Required Python Packages
With your virtual environment active, install all the necessary libraries with a single command.
#### PowerShell
    pip install PyQt6 matplotlib pandas numpy openpyxl zhinst
You are now ready to run the program!

## 🚀 Running the Application
1. Make sure your ZI Lock-In and Thorlabs motors are physically connected to the computer via USB.
2. Open a new terminal, navigate to your project folder, and activate the virtual environment:
#### PowerShell
    cd C:\Users\YourUser\Documents\ScanSoftware
    .\myenv\Scripts\activate
3. Run the main script:
#### PowerShell
    python main.py
The GUI should now appear.

## 📝 User Guide: How to Take Data
Follow this workflow to perform a scan:
1. **Connect to ZI Lock-In:** Verify the "**_Device Serial_**" is correct and click the "**_Connect_**" button in the "**_Zurich Instruments Control_**" section. The status label should turn green.
2. **Connect to Motors:** Verify the serial numbers for your X and Y motors are correct. Click the "**_Connect Motors_**" button. The log will confirm a successful connection.
3. **Home Motors (Optional):** Click the "**_Home Motors_**" button to send the motors to their zero position. This is recommended for the first run to establish a known starting point, but is optional for subsequent scans.
4. **Configure Scan Parameters:**
    * Enter the **_Start_**, **_End_**, and **_Step size_** (in mm) for both the X-Axis and Y-Axis.
    * Set the **_Move Delay (s)_**. This is a crucial settling time that allows vibrations to cease after a motor move and before data is taken.
5. **Select Data to Save:** Check the boxes for each data channel you wish to save in the 2D map file (e.g., Frequency, R, X, etc.).
6. **Choose Save Location:** Click "**_Browse_**" to select the folder where your data files will be saved.
7. **Start Scan:** Click the green "**_START SCAN_**" button. The scan will begin, and the progress bar and live plot will update. All controls will be disabled during the scan.
8. **Stop Scan:** To end a scan prematurely, click the red "**_STOP SCAN_**" button.

## 📁 Output Files
Upon successful completion of a scan, three Excel (.xlsx) files will be created in your chosen save folder, all sharing the same timestamp:
1. **YYYYMMDD-HHMMSS_scan_maps.xlsx:**
    * This is the main data file.
    * It contains a separate worksheet for each data type you selected (e.g., "freq_map", "r_map"). 
    * Each sheet is a 2D grid of values with X positions as the index (rows) and Y positions as the columns.

2. **YYYYMMDD-HHMMSS_first_data.xlsx:**
    * A table containing the first data point (frequency[0], timestamp[0]) from the data packet received at each (x, y) coordinate.

3. **YYYYMMDD-HHMMSS_avg_data.xlsx:**
    * A table containing the averaged data (avg_frequency, avg_timestamp) from the data packet received at each (x, y) coordinate.

## ❓ Troubleshooting
* **Error: ModuleNotFoundError: No module named '...'**
    * Cause: You either forgot to activate the virtual environment or did not install all the required packages.
    * Solution: Activate the environment (.\myenv\Scripts\activate) and run the pip install ... command from Step 5 again.

* **Error: Failed to load Kinesis DLLs**
    * Cause: The Thorlabs Kinesis software is not installed, or it was installed in a non-default location.
    * Solution: Install the Kinesis software from the Thorlabs website to the default directory.

* **Motor Connection Fails / Times Out**
    * Cause: The motor is not properly connected, the serial number is wrong, or the Kinesis drivers are not working.
    * Solution: Check the physical USB connection. Verify the serial number in the GUI matches the one on the motor controller. Restart the program and the motor controller.