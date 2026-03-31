# Smart Attendance System

Desktop attendance app built with **Python**, **OpenCV**, and **Tkinter**.  
The main interface is the **GUI** (`gui_app.py`): register students with a webcam photo, mark attendance using the camera, view reports, and export records.

This README follows the recommended layout: **one virtual environment at the repository root** (`.venv`) and running the app from the `src` folder so data files are created in the right place.

---

## What you need

| Requirement | Notes |
|-------------|--------|
| **Python** | 3.10+ (3.11–3.13 work well on Windows). |
| **Webcam** | Used for registration and attendance. |
| **Git** (optional) | Only if you clone from GitHub. |

**Windows:** Tkinter is included with the python.org installer. If `import tkinter` fails, run the installer again and enable *tcl/tk*.

**Paths:** The project lives under a folder with spaces: `Attandance with Facial\attendance_system\`. Always quote paths in commands when needed.

---

## Repository layout (important)

```
Smart-Attendance-System-main/          ← repo root: create .venv HERE
├── .gitignore
├── README.md
└── Attandance with Facial/
    └── attendance_system/
        ├── requirements.txt
        └── src/
            ├── gui_app.py              ← main GUI (use this)
            ├── main.py                 ← optional CLI (uses face_recognition + SQLite)
            ├── face_recognition_system.py
            ├── database_manager.py
            └── data/                   ← created when you run the GUI (from src/)
                ├── students.json
                ├── attendance.csv
                └── students/
```

**Run all commands with your working directory set to**  
`Attandance with Facial\attendance_system\src`  
so that `data/`, `students.json`, and `attendance.csv` are created next to the scripts (as the code expects relative paths like `data/students`).

---

## Setup (root virtual environment)

### 1. Open a terminal at the **repo root**

Example (replace with your actual clone path):

```powershell
cd "D:\Smart-Attendance-System-main"
```

### 2. Create the venv at the root (recommended name: `.venv`)

**Windows (python.org launcher):**

```powershell
py -3.12 -m venv .venv
```

Use whatever Python you prefer (`py -3.11`, `py -3.13`, etc.), as long as it’s 64-bit and 3.10+.

### 3. Activate the venv

**PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Command Prompt:**

```cmd
.\.venv\Scripts\activate.bat
```

**Git Bash:**

```bash
source .venv/Scripts/activate
```

### 4. Install dependencies

From the **repo root**, install packages listed for the attendance app:

```powershell
python -m pip install --upgrade pip
python -m pip install -r "Attandance with Facial\attendance_system\requirements.txt"
```

**GUI-only tip:** The file `requirements.txt` includes `face-recognition`, which pulls in **dlib** and can be difficult to build on Windows. If you only need the **GUI** and installation fails, install a minimal set:

```powershell
python -m pip install opencv-python numpy pandas pillow openpyxl
```

Then set up `face-recognition` / `dlib` later if you want the **CLI** (`main.py`).

---

## How to run the project (same workflow as day-to-day use)

**Do not** run `gui_app.py` from the repo root without changing directories first, or `data/` may end up in the wrong folder.

### PowerShell

```powershell
cd "D:\Smart-Attendance-System-main\Attandance with Facial\attendance_system\src"
& "D:\Smart-Attendance-System-main\.venv\Scripts\python.exe" .\gui_app.py
```

### Command Prompt

```cmd
cd /d "D:\Smart-Attendance-System-main\Attandance with Facial\attendance_system\src"
"D:\Smart-Attendance-System-main\.venv\Scripts\python.exe" gui_app.py
```

### Git Bash

```bash
cd "/d/Smart-Attendance-System-main/Attandance with Facial/attendance_system/src"
"/d/Smart-Attendance-System-main/.venv/Scripts/python.exe" gui_app.py
```

If your venv is **activated**, you can simply run:

```bash
cd "Attandance with Facial/attendance_system/src"
python gui_app.py
```

---

## Using the GUI (short guide)

1. **Register Student**  
   Enter student ID and name, use **Capture Photo** when one face is clearly in frame, then **Register Student**.

2. **Take Attendance**  
   Click **Start Attendance**, allow camera access, line up with the camera. The app matches the live face to stored photos and marks attendance (with duplicate checks per day).

3. **Manage Students**  
   Edit or remove entries; student photos live under `src/data/students/`.

4. **View Reports**  
   Open daily reports or export to Excel (requires `openpyxl`, already in `requirements.txt`).

---

## Optional: CLI (`main.py`)

The CLI uses **`face_recognition`**, **SQLite** (`database/attendance.db`), and a different flow. From `src`:

```powershell
cd "D:\Smart-Attendance-System-main\Attandance with Facial\attendance_system\src"
"D:\Smart-Attendance-System-main\.venv\Scripts\python.exe" main.py
```

You need a working `face-recognition` + **dlib** install for this path.

---

## Troubleshooting

| Issue | What to try |
|-------|--------------|
| **Camera not opening** | Close other apps using the webcam; on Windows try plugging the camera in again or check privacy settings (Camera access). |
| **`python` not found** | Use `py` launcher or full path to `.venv\Scripts\python.exe`. |
| **Wrong / empty data** | Always start the app from `attendance_system\src` so `data/` is next to `gui_app.py`. |
| **`face-recognition` install fails** | Use GUI-only minimal `pip install` (see above) or install a **prebuilt dlib wheel** for your Python version, then retry `face-recognition`. |
| **Paths with spaces** | Quote paths: `"D:\...\Smart-Attendance-System-main\..."`. |

---

## License / attributions

Add your license and credits here if you publish the repo.

---

## Contributing

Fork, branch, and open a PR. Keep `data/` and `.venv/` out of Git (they are listed in `.gitignore`).
