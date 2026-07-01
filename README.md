# Automated Attendance System using Face Recognition

This is a complete, modular, real-time Python-based Automated Attendance System using Face Recognition, OpenCV, and pandas. The system recognizes individuals from a camera feed, marks their attendance with timestamps, and writes it directly to daily CSV files without duplicates.

---

## Features
- **Real-Time Recognition:** Alternate-frame processing optimizations to maintain high FPS during live detection.
- **Dynamic Registration:** Register a new person directly from the live video feed using the hotkey `n` and entering their name.
- **Persistence & Duplication Control:** Reads today's existing records on startup to avoid double-marking on restart.
- **Visual Heads-Up Display (HUD):** Shows FPS counter, live attendance counts, name labels (green for known, red for unknown), and shortcut guides.
- **Robust Error Handling:** Falls back to a mock/simulation mode if no physical webcam is detected so the software can still be demonstrated.
- **Console Reporting:** Instantly generate formatted tables showing who was marked present today.

---

## Project Structure
```text
attendance_system/
├── dataset/                     # Folder containing face images (e.g., Alice.jpg, Bob.jpg)
├── attendance/                  # Folder containing daily attendance records (.csv)
├── encodings/                   # Folder containing the compiled pickle file
├── main.py                      # Core camera detection loop & UI application
├── face_encoder.py              # Compiles images in dataset/ into face encodings
├── attendance_marker.py         # Appends attendances to CSV and checks for duplicates
├── utils.py                     # Directory creation, reports, and email notifications helper
└── requirements.txt             # Python dependencies
```

---

## Installation & Setup

### Prerequisites for Windows Users
Since `face-recognition` relies on `dlib` (a C++ library), you must have C++ compiling tools installed:
1. Download and install [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/).
2. During the installation, select the **Desktop development with C++** workload.
3. Install CMake:
   ```bash
   pip install cmake
   ```

### Step 1: Set Up a Virtual Environment
Initialize and activate a virtual environment to manage dependencies cleanly.
```bash
# Create the environment
python -m venv venv

# Activate on Windows (Command Prompt)
venv\Scripts\activate.bat

# Activate on Windows (PowerShell)
venv\Scripts\Activate.ps1

# Activate on macOS/Linux
source venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

---

## How to Use

### 1. Populate the Dataset
Place clean, single-face photos in the `dataset/` directory.
- Name each image after the person: `Alice.jpg`, `Bob.png`, `Charlie.jpeg`.
- **Note:** The filename (without extension) is registered as the person's name.

### 2. Encode Faces
Run the encoding script to parse the images and generate the facial features database:
```bash
python face_encoder.py
```
This produces `encodings/encodings.pickle`.

### 3. Run the Attendance App
Run the main program:
```bash
python main.py
```

### Live Camera Controls
When the camera screen is active, you can use the following keys:
- **`q`**: Quit the application and save log report.
- **`r`**: Reset today's attendance (creates a backup file and starts fresh).
- **`s`**: Print current attendance session report directly to the console.
- **`n`**: Register a new person. Ensure the person is centered in the camera, press `n`, and enter their name in the popup dialog box. The system will save their face and dynamically compile and load their profile.

---

## CSV Export & Spreadsheet Integration
Attendance files are saved automatically under `attendance/attendance_YYYY-MM-DD.csv` with columns:
`Name, Date, Time, Status`

To view or analyze in Excel or Google Sheets:
1. Open Microsoft Excel or Google Sheets.
2. Select **File -> Import** (or **Open**) and choose the CSV file from your `attendance/` folder.
3. If importing into Excel, specify comma `,` as the delimiter and UTF-8 encoding.
