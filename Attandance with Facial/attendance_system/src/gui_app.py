import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import cv2
import numpy as np
import os
import json
from datetime import datetime
import pandas as pd
import threading
from PIL import Image, ImageTk
import time

class AttendanceSystem:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Attendance System")
        self.root.geometry("800x600")
        
        # Define color scheme
        self.colors = {
            'primary': '#4A90E2',      # Light blue
            'secondary': '#F5F5F5',    # Light gray
            'accent': '#50E3C2',       # Mint green
            'text': '#333333',         # Dark gray
            'background': '#FFFFFF',   # White
            'success': '#82C91E',      # Light green
            'warning': '#FFA94D',      # Light orange
            'error': '#FF6B6B'         # Light red
        }
        
        # Configure root window
        self.root.configure(bg=self.colors['background'])
        
        # Initialize storage
        self.students_dir = "data/students"
        self.attendance_file = "data/attendance.csv"
        self.students_data = "data/students.json"
        
        # Load face detection model
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Create directories and initialize files
        self.initialize_storage()
        
        # Load or create students data
        self.load_students_data()
        
        self.setup_gui()
    
    def initialize_storage(self):
        """Initialize storage directories and files"""
        # Create directories
        os.makedirs(self.students_dir, exist_ok=True)
        os.makedirs(os.path.dirname(self.attendance_file), exist_ok=True)
        
        # Create attendance file if it doesn't exist
        if not os.path.exists(self.attendance_file):
            # Create empty DataFrame with columns
            df = pd.DataFrame(columns=['Date', 'Time', 'Student ID', 'Name'])
            # Save to CSV
            df.to_csv(self.attendance_file, index=False)
    
    def load_students_data(self):
        if os.path.exists(self.students_data):
            with open(self.students_data, 'r') as f:
                self.students = json.load(f)
        else:
            self.students = {}
            self.save_students_data()
    
    def save_students_data(self):
        with open(self.students_data, 'w') as f:
            json.dump(self.students, f)
    
    def setup_gui(self):
        # Configure styles
        style = ttk.Style()
        style.theme_use('clam')  # Use clam theme as base
        
        # Configure common styles
        style.configure('TFrame', background=self.colors['background'])
        style.configure('TLabel', 
                       background=self.colors['background'],
                       foreground=self.colors['text'],
                       font=('Helvetica', 10))
        
        # Configure button styles
        style.configure('TButton',
                       background=self.colors['primary'],
                       foreground='white',
                       padding=8,
                       font=('Helvetica', 10, 'bold'))
        
        style.map('TButton',
                 background=[('active', self.colors['accent'])],
                 foreground=[('active', 'white')])
        
        # Configure notebook style
        style.configure('TNotebook',
                       background=self.colors['background'],
                       tabmargins=[2, 5, 2, 0])
        
        style.configure('TNotebook.Tab',
                       background=self.colors['secondary'],
                       foreground=self.colors['text'],
                       padding=[10, 5],
                       font=('Helvetica', 10))
        
        style.map('TNotebook.Tab',
                 background=[('selected', self.colors['primary'])],
                 foreground=[('selected', 'white')])
        
        # Configure Treeview style
        style.configure('Treeview',
                       background=self.colors['background'],
                       foreground=self.colors['text'],
                       fieldbackground=self.colors['background'],
                       font=('Helvetica', 10))
        
        style.configure('Treeview.Heading',
                       background=self.colors['primary'],
                       foreground='white',
                       font=('Helvetica', 10, 'bold'))
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(pady=10, expand=True, fill='both', padx=20)
        
        # Registration tab
        reg_frame = ttk.Frame(notebook, padding=20)
        notebook.add(reg_frame, text="Register Student")
        
        # Manage Students tab (NEW)
        manage_frame = ttk.Frame(notebook, padding=20)
        notebook.add(manage_frame, text="Manage Students")
        
        # Attendance tab
        att_frame = ttk.Frame(notebook, padding=20)
        notebook.add(att_frame, text="Take Attendance")
        
        # Reports tab
        rep_frame = ttk.Frame(notebook, padding=20)
        notebook.add(rep_frame, text="View Reports")
        
        self.setup_registration_tab(reg_frame)
        self.setup_manage_students_tab(manage_frame)
        self.setup_attendance_tab(att_frame)
        self.setup_reports_tab(rep_frame)
    
    def setup_registration_tab(self, parent):
        # Create a frame for better organization
        form_frame = ttk.Frame(parent)
        form_frame.pack(expand=True, padx=20, pady=20)
        
        # Title label
        title_label = ttk.Label(form_frame, 
                              text="Student Registration",
                              font=('Helvetica', 16, 'bold'),
                              foreground=self.colors['primary'])
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Student details with improved styling
        ttk.Label(form_frame, 
                 text="Student ID:",
                 font=('Helvetica', 10, 'bold')).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.student_id = ttk.Entry(form_frame, width=30, font=('Helvetica', 10))
        self.student_id.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(form_frame, 
                 text="Name:",
                 font=('Helvetica', 10, 'bold')).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.student_name = ttk.Entry(form_frame, width=30, font=('Helvetica', 10))
        self.student_name.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Camera feed label with border
        camera_frame = ttk.Frame(form_frame, style='Camera.TFrame')
        camera_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        self.reg_camera_label = ttk.Label(camera_frame)
        self.reg_camera_label.pack(padx=10, pady=10)
        
        # Buttons with improved styling
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        self.capture_button = ttk.Button(button_frame, 
                                       text="Capture Photo",
                                       command=self.capture_student_photo,
                                       style='Action.TButton')
        self.capture_button.pack(side='left', padx=10)
        
        register_button = ttk.Button(button_frame, 
                                   text="Register Student",
                                   command=self.register_student,
                                   style='Action.TButton')
        register_button.pack(side='left', padx=10)
        
        # Configure additional styles
        style = ttk.Style()
        style.configure('Camera.TFrame', 
                       background=self.colors['secondary'],
                       relief='solid',
                       borderwidth=1)
        
        style.configure('Action.TButton',
                       background=self.colors['accent'],
                       foreground='white',
                       padding=10,
                       font=('Helvetica', 10, 'bold'))
        
        style.map('Action.TButton',
                 background=[('active', self.colors['primary'])],
                 foreground=[('active', 'white')])
    
    def setup_manage_students_tab(self, parent):
        """Setup the manage students tab for editing student information"""
        # Main container
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title label
        title_label = ttk.Label(main_frame, 
                              text="Manage Students",
                              font=('Helvetica', 16, 'bold'),
                              foreground=self.colors['primary'])
        title_label.pack(pady=(0, 20))
        
        # Top section - Student list
        list_label = ttk.Label(main_frame,
                              text="Registered Students",
                              font=('Helvetica', 12, 'bold'))
        list_label.pack(pady=(0, 10))
        
        # Student list with scrollbar
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill='both', expand=True, pady=(0, 20))
        
        # Create treeview
        self.students_list = ttk.Treeview(
            list_frame,
            columns=('Student ID', 'Name'),
            show='headings',
            height=10,
            style='Custom.Treeview'
        )
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(
            list_frame,
            orient='vertical',
            command=self.students_list.yview
        )
        self.students_list.configure(yscrollcommand=scrollbar.set)
        
        # Configure columns
        self.students_list.heading('Student ID', text='Student ID')
        self.students_list.heading('Name', text='Name')
        
        self.students_list.column('Student ID', width=200, anchor='center')
        self.students_list.column('Name', width=300, anchor='center')
        
        # Pack list and scrollbar
        self.students_list.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load students into list
        self.refresh_students_list()
        
        # Bottom section - Edit form
        edit_frame = ttk.Frame(main_frame)
        edit_frame.pack(fill='x', pady=10)
        
        edit_label = ttk.Label(edit_frame,
                              text="Edit Selected Student",
                              font=('Helvetica', 12, 'bold'))
        edit_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # Edit fields
        ttk.Label(edit_frame, 
                 text="New Student ID:",
                 font=('Helvetica', 10, 'bold')).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.edit_student_id = ttk.Entry(edit_frame, width=30, font=('Helvetica', 10))
        self.edit_student_id.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(edit_frame, 
                 text="New Name:",
                 font=('Helvetica', 10, 'bold')).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.edit_student_name = ttk.Entry(edit_frame, width=30, font=('Helvetica', 10))
        self.edit_student_name.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Buttons
        button_frame = ttk.Frame(edit_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame,
                  text="Load Selected",
                  command=self.load_student_for_edit,
                  style='TButton').pack(side='left', padx=5)
        
        ttk.Button(button_frame,
                  text="Update Student",
                  command=self.update_student,
                  style='Action.TButton').pack(side='left', padx=5)
        
        ttk.Button(button_frame,
                  text="Delete Student",
                  command=self.delete_student,
                  style='Warning.TButton').pack(side='left', padx=5)
        
        ttk.Button(button_frame,
                  text="Refresh List",
                  command=self.refresh_students_list,
                  style='TButton').pack(side='left', padx=5)
    
    def refresh_students_list(self):
        """Refresh the students list in manage tab"""
        # Clear existing items
        for item in self.students_list.get_children():
            self.students_list.delete(item)
        
        # Add all students
        for student_id, data in self.students.items():
            self.students_list.insert('', 'end', 
                                     values=(student_id, data['name']))
    
    def load_student_for_edit(self):
        """Load selected student data into edit fields"""
        selection = self.students_list.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student from the list")
            return
        
        item = self.students_list.item(selection[0])
        student_id = item['values'][0]
        name = item['values'][1]
        
        # Store current student ID for reference
        self.current_edit_student_id = student_id
        
        # Load into edit fields
        self.edit_student_id.delete(0, tk.END)
        self.edit_student_id.insert(0, student_id)
        
        self.edit_student_name.delete(0, tk.END)
        self.edit_student_name.insert(0, name)
    
    def update_student(self):
        """Update student information"""
        if not hasattr(self, 'current_edit_student_id'):
            messagebox.showwarning("Warning", "Please load a student first by clicking 'Load Selected'")
            return
        
        old_id = self.current_edit_student_id
        new_id = self.edit_student_id.get().strip()
        new_name = self.edit_student_name.get().strip()
        
        if not new_id or not new_name:
            messagebox.showerror("Error", "Please enter both Student ID and Name")
            return
        
        if new_id != old_id and new_id in self.students:
            messagebox.showerror("Error", f"Student ID {new_id} already exists")
            return
        
        try:
            # Get old student data
            old_data = self.students[old_id]
            old_photo = old_data['photo']
            
            # If ID changed, rename photo file
            if new_id != old_id:
                new_photo = os.path.join(self.students_dir, f"{new_id}.jpg")
                if os.path.exists(old_photo):
                    os.rename(old_photo, new_photo)
                else:
                    new_photo = old_photo
                
                # Remove old entry
                del self.students[old_id]
            else:
                new_photo = old_photo
            
            # Update student data
            self.students[new_id] = {
                "name": new_name,
                "photo": new_photo
            }
            
            # Update attendance records if ID changed
            if new_id != old_id:
                try:
                    df = pd.read_csv(self.attendance_file)
                    df.loc[df['Student ID'] == old_id, 'Student ID'] = new_id
                    df.to_csv(self.attendance_file, index=False)
                except Exception as e:
                    print(f"Error updating attendance records: {str(e)}")
            
            # Save changes
            self.save_students_data()
            
            # Refresh list
            self.refresh_students_list()
            
            # Clear edit fields
            self.edit_student_id.delete(0, tk.END)
            self.edit_student_name.delete(0, tk.END)
            delattr(self, 'current_edit_student_id')
            
            messagebox.showinfo("Success", f"Student updated successfully! {old_id} -> {new_id}: {new_name}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error updating student: {str(e)}")
            print(f"Error updating student: {str(e)}")
    
    def delete_student(self):
        """Delete selected student"""
        selection = self.students_list.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student from the list")
            return
        
        item = self.students_list.item(selection[0])
        student_id = item['values'][0]
        name = item['values'][1]
        
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete {name} ({student_id})?"):
            try:
                # Remove photo file
                if student_id in self.students:
                    photo_path = self.students[student_id]['photo']
                    if os.path.exists(photo_path):
                        os.remove(photo_path)
                    
                    # Remove from students dict
                    del self.students[student_id]
                    
                    # Save changes
                    self.save_students_data()
                    
                    # Refresh list
                    self.refresh_students_list()
                    
                    # Clear edit fields if this student was loaded
                    if hasattr(self, 'current_edit_student_id') and self.current_edit_student_id == student_id:
                        self.edit_student_id.delete(0, tk.END)
                        self.edit_student_name.delete(0, tk.END)
                        delattr(self, 'current_edit_student_id')
                    
                    messagebox.showinfo("Success", f"Student {name} deleted successfully")
                    
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting student: {str(e)}")
                print(f"Error deleting student: {str(e)}")
    
    def setup_attendance_tab(self, parent):
        """Setup the attendance tab with camera feed and controls"""
        # Main container for attendance tab
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title label
        title_label = ttk.Label(main_frame, 
                              text="Attendance System",
                              font=('Helvetica', 16, 'bold'),
                              foreground=self.colors['primary'])
        title_label.pack(pady=(0, 20))
        
        # Left panel - Camera Feed
        left_panel = ttk.Frame(main_frame)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 20))
        
        # Success notification panel (initially hidden)
        self.success_panel = tk.Frame(left_panel, bg=self.colors['success'], height=60)
        self.success_panel.pack(fill='x', pady=(0, 10))
        self.success_panel.pack_forget()  # Hide initially
        
        self.success_label = tk.Label(
            self.success_panel,
            text="",
            font=('Helvetica', 14, 'bold'),
            bg=self.colors['success'],
            fg='white',
            pady=15
        )
        self.success_label.pack()
        
        # Camera frame with border
        camera_frame = ttk.Frame(left_panel, style='Camera.TFrame')
        camera_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Camera label for video feed
        self.camera_label = ttk.Label(camera_frame)
        self.camera_label.pack(expand=True, pady=10)
        
        # Control buttons
        control_frame = ttk.Frame(left_panel)
        control_frame.pack(fill='x', pady=10)
        
        button_row1 = ttk.Frame(control_frame)
        button_row1.pack(fill='x', pady=5)
        
        self.attendance_button = ttk.Button(
            button_row1,
            text="Start Attendance",
            command=self.toggle_attendance,
            style='Action.TButton'
        )
        self.attendance_button.pack(side='left', padx=5, expand=True, fill='x')
        
        self.reset_button = ttk.Button(
            button_row1,
            text="Reset Today's Marks",
            command=self.reset_todays_marks,
            style='Warning.TButton'
        )
        self.reset_button.pack(side='left', padx=5, expand=True, fill='x')
        
        # Right panel - Attendance List
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side='right', fill='both', expand=True)
        
        # Status label with improved styling
        self.attendance_status = ttk.Label(
            right_panel, 
            text="Ready",
            font=('Helvetica', 12),
            foreground=self.colors['text']
        )
        self.attendance_status.pack(pady=5)
        
        # Attendance list with scrollbar
        list_frame = ttk.Frame(right_panel)
        list_frame.pack(fill='both', expand=True)
        
        # Configure attendance list
        self.attendance_list = ttk.Treeview(
            list_frame,
            columns=('Time', 'Student ID', 'Name'),
            show='headings',
            height=15,
            style='Custom.Treeview'
        )
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(
            list_frame,
            orient='vertical',
            command=self.attendance_list.yview
        )
        self.attendance_list.configure(yscrollcommand=scrollbar.set)
        
        # Configure columns
        self.attendance_list.heading('Time', text='Time')
        self.attendance_list.heading('Student ID', text='Student ID')
        self.attendance_list.heading('Name', text='Name')
        
        self.attendance_list.column('Time', width=100, anchor='center')
        self.attendance_list.column('Student ID', width=100, anchor='center')
        self.attendance_list.column('Name', width=150, anchor='center')
        
        # Pack list and scrollbar
        self.attendance_list.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Configure additional styles
        style = ttk.Style()
        style.configure('Custom.Treeview',
                       background=self.colors['background'],
                       foreground=self.colors['text'],
                       fieldbackground=self.colors['background'],
                       font=('Helvetica', 10))
        
        style.configure('Custom.Treeview.Heading',
                       background=self.colors['primary'],
                       foreground='white',
                       font=('Helvetica', 10, 'bold'))
        
        # Configure row colors
        style.map('Custom.Treeview',
                 background=[('selected', self.colors['accent'])],
                 foreground=[('selected', 'white')])
    
    def toggle_attendance(self):
        """Toggle attendance system on/off"""
        if hasattr(self, 'camera_active') and self.camera_active:
            self.camera_active = False
            self.attendance_button.configure(text="Start Attendance")
        else:
            self.start_attendance()

    def start_attendance(self):
        """Start the attendance marking process"""
        if not self.students:
            messagebox.showerror("Error", "No students registered")
            return
        
        self.camera_active = True
        self.attendance_button.configure(text="Stop Attendance")
        
        # Start attendance loop in a separate thread immediately
        self.attendance_thread = threading.Thread(target=self.attendance_loop)
        self.attendance_thread.daemon = True
        self.attendance_thread.start()

    def attendance_loop(self):
        """Attendance marking loop"""
        try:
            # Initialize camera with minimal settings first
            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not cap.isOpened():
                messagebox.showerror("Error", "Cannot access camera")
                self.camera_active = False
                self.attendance_button.configure(text="Start Attendance")
                return

            # Set MJPG format immediately for faster startup
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            
            # Get and show first frame immediately without any processing
            ret, frame = cap.read()
            if ret:
                self.update_camera_feed(frame)

            # Now set remaining properties
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

            # Get today's already marked students from CSV to avoid duplicates
            marked_students = self.get_todays_marked_students()
            last_process_time = time.time()
            last_ui_update = time.time()
            face_match_counter = {}  # Track consecutive matches
            
            # Update status with initial count
            self.update_attendance_status(len(marked_students))

            while self.camera_active:
                ret, frame = cap.read()
                if not ret:
                    continue

                current_time = time.time()

                # Update UI at ~30 FPS
                if current_time - last_ui_update > 0.033:
                    # Create display frame
                    display = frame.copy()

                    # Simple face detection with minimal processing
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    faces = self.face_cascade.detectMultiScale(
                        gray,
                        scaleFactor=1.3,
                        minNeighbors=3,
                        minSize=(50, 50)
                    )

                    # Draw rectangles and text
                    for (x, y, w, h) in faces:
                        cv2.rectangle(display, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(display, "Detecting...", (x, y-10),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                    # Add status text
                    status_text = f"Scanning... ({len(marked_students)}/{len(self.students)} marked)"
                    cv2.putText(display, status_text, (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                    # Update the UI
                    self.update_camera_feed(display)
                    last_ui_update = current_time

                # Process faces for attendance every 300ms
                if current_time - last_process_time > 0.3:
                    # Reset face match counter for faces not seen in this frame
                    current_faces = set()
                    
                    for (x, y, w, h) in faces:
                        # Extract face region with padding
                        padding = int(w * 0.2)
                        x1 = max(0, x - padding)
                        y1 = max(0, y - padding)
                        x2 = min(frame.shape[1], x + w + padding)
                        y2 = min(frame.shape[0], y + h + padding)
                        
                        face_img = frame[y1:y2, x1:x2]
                        best_match = None
                        highest_score = 0
                        
                        # Check for matches - CONTINUES SCANNING ALL STUDENTS
                        for student_id, data in self.students.items():
                            if student_id not in marked_students:
                                registered_face = cv2.imread(data["photo"])
                                if registered_face is not None:
                                    # Calculate similarity score
                                    if self.compare_faces(face_img, registered_face):
                                        # Initialize counter if not exists
                                        if student_id not in face_match_counter:
                                            face_match_counter[student_id] = 1
                                        else:
                                            face_match_counter[student_id] += 1
                                        
                                        current_faces.add(student_id)
                                        
                                        # Mark attendance after 3 consecutive matches
                                        if face_match_counter[student_id] >= 3:
                                            self.root.after(0, lambda s=student_id: self.mark_attendance(s))
                                            marked_students.add(student_id)
                                            face_match_counter.pop(student_id, None)
                                            # Update count
                                            self.root.after(0, lambda: self.update_attendance_status(len(marked_students)))
                                            break
                    
                    # Reset counter for faces not seen in this frame
                    for student_id in list(face_match_counter.keys()):
                        if student_id not in current_faces:
                            face_match_counter.pop(student_id, None)
                            
                    last_process_time = current_time

                # Small sleep to prevent high CPU usage
                time.sleep(0.001)

        except Exception as e:
            print(f"Camera error: {str(e)}")
            messagebox.showerror("Error", f"Camera error: {str(e)}")
        finally:
            if cap is not None:
                cap.release()
            self.camera_active = False
            self.attendance_button.configure(text="Start Attendance")
            self.camera_label.configure(image='')
            self.photo = None

    def capture_student_photo(self):
        student_id = self.student_id.get()
        if not student_id:
            messagebox.showerror("Error", "Please enter student ID first")
            return

        # Initialize camera with DirectShow
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            messagebox.showerror("Error", "Cannot access camera")
            return

        # Set only essential properties
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        def capture_photo(event=None):
            if hasattr(self, 'current_frame') and hasattr(self, 'current_faces') and len(self.current_faces) == 1:
                try:
                    x, y, w, h = self.current_faces[0]
                    
                    # Add padding around face
                    padding = int(w * 0.2)
                    x1 = max(0, x - padding)
                    y1 = max(0, y - padding)
                    x2 = min(self.current_frame.shape[1], x + w + padding)
                    y2 = min(self.current_frame.shape[0], y + h + padding)
                    
                    # Extract face region
                    face = self.current_frame[y1:y2, x1:x2]
                    
                    # Resize to standard size
                    face = cv2.resize(face, (200, 200))
                    
                    # Save photo
                    photo_path = os.path.join(self.students_dir, f"{student_id}.jpg")
                    cv2.imwrite(photo_path, face)
                    
                    self.capture_active = False
                    messagebox.showinfo("Success", "Photo captured successfully!")
                    return
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save photo: {str(e)}")

        def update_capture_feed():
            if not hasattr(self, 'capture_active') or not self.capture_active:
                cap.release()
                self.reg_camera_label.configure(image='')
                self.capture_button.configure(text="Capture Photo")
                # Unbind space key
                self.root.unbind('<space>')
                return

            ret, frame = cap.read()
            if ret:
                # Store current frame
                self.current_frame = frame.copy()
                
                # Create display frame
                display = frame.copy()

                # Simple face detection
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.3,
                    minNeighbors=3,
                    minSize=(50, 50)
                )

                # Store current faces
                self.current_faces = faces

                # Draw rectangle and text
                if len(faces) == 1:
                    x, y, w, h = faces[0]
                    cv2.rectangle(display, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(display, "Press SPACE to capture", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                else:
                    cv2.putText(display, "Position your face in frame", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                # Update the UI
                display = cv2.resize(display, (640, 480))
                frame_rgb = cv2.cvtColor(display, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(image=img)
                self.reg_camera_label.configure(image=photo)
                self.reg_camera_label.image = photo

            # Schedule next update
            self.root.after(33, update_capture_feed)  # ~30 FPS

        # Toggle capture mode
        if hasattr(self, 'capture_active') and self.capture_active:
            self.capture_active = False
            self.capture_button.configure(text="Capture Photo")
            self.root.unbind('<space>')
        else:
            self.capture_active = True
            self.capture_button.configure(text="Stop Capture")
            # Bind space key for capture
            self.root.bind('<space>', capture_photo)
            update_capture_feed()

    def register_student(self):
        student_id = self.student_id.get()
        name = self.student_name.get()
        
        if not student_id or not name:
            messagebox.showerror("Error", "Please fill all fields")
            return
        
        photo_path = os.path.join(self.students_dir, f"{student_id}.jpg")
        if not os.path.exists(photo_path):
            messagebox.showerror("Error", "Please capture photo first")
            return
        
        # Save student data
        self.students[student_id] = {
            "name": name,
            "photo": photo_path
        }
        self.save_students_data()
        
        messagebox.showinfo("Success", f"Student {name} registered successfully!")
        self.student_id.delete(0, tk.END)
        self.student_name.delete(0, tk.END)
    
    def compare_faces(self, face1, face2):
        """Compare two face images for matching with improved accuracy"""
        try:
            # Resize images to same size
            size = (200, 200)
            face1 = cv2.resize(face1, size)
            face2 = cv2.resize(face2, size)
            
            # Convert to grayscale
            face1_gray = cv2.cvtColor(face1, cv2.COLOR_BGR2GRAY)
            face2_gray = cv2.cvtColor(face2, cv2.COLOR_BGR2GRAY)
            
            # Apply histogram equalization
            face1_gray = cv2.equalizeHist(face1_gray)
            face2_gray = cv2.equalizeHist(face2_gray)
            
            # Calculate MSE (Mean Squared Error)
            mse = np.mean((face1_gray - face2_gray) ** 2)
            
            # Calculate structural similarity index
            score = cv2.matchTemplate(face1_gray, face2_gray, cv2.TM_CCOEFF_NORMED)[0][0]
            
            # Combined threshold check
            mse_threshold = 1800  # Stricter MSE threshold
            score_threshold = 0.65  # Higher similarity requirement
            
            return mse < mse_threshold and score > score_threshold
            
        except Exception as e:
            print(f"Error comparing faces: {str(e)}")
            return False

    def setup_reports_tab(self, parent):
        # Main container
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title label
        title_label = ttk.Label(main_frame, 
                              text="Attendance Reports",
                              font=('Helvetica', 16, 'bold'),
                              foreground=self.colors['primary'])
        title_label.pack(pady=(0, 20))
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=10)
        
        # Action buttons with improved styling
        ttk.Button(button_frame, 
                  text="Generate Daily Report",
                  command=self.generate_daily_report,
                  style='Action.TButton').pack(side='left', padx=5)
        
        ttk.Button(button_frame, 
                  text="Export to Excel",
                  command=self.export_to_excel,
                  style='Action.TButton').pack(side='left', padx=5)
        
        ttk.Button(button_frame, 
                  text="Delete Today's Attendance",
                  command=self.delete_todays_attendance,
                  style='Warning.TButton').pack(side='left', padx=5)
        
        ttk.Button(button_frame, 
                  text="Clear All Data",
                  command=self.clear_all_data,
                  style='Danger.TButton').pack(side='left', padx=5)
        
        # Configure additional button styles
        style = ttk.Style()
        style.configure('Warning.TButton',
                       background=self.colors['warning'],
                       foreground='white',
                       padding=10,
                       font=('Helvetica', 10, 'bold'))
        
        style.configure('Danger.TButton',
                       background=self.colors['error'],
                       foreground='white',
                       padding=10,
                       font=('Helvetica', 10, 'bold'))
        
        style.map('Warning.TButton',
                 background=[('active', self.colors['warning'])],
                 foreground=[('active', 'white')])
        
        style.map('Danger.TButton',
                 background=[('active', self.colors['error'])],
                 foreground=[('active', 'white')])

    def update_camera_feed(self, frame):
        """Update camera feed in GUI without flashing"""
        try:
            if frame is None:
                return
            
            # Basic frame processing
            frame = cv2.resize(frame, (640, 480))
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Convert to PhotoImage and update display
            img = Image.fromarray(frame_rgb)
            photo = ImageTk.PhotoImage(image=img)
            self.camera_label.configure(image=photo)
            self.photo = photo
            self.camera_label.image = photo
            
        except Exception as e:
            print(f"Error updating camera feed: {str(e)}")

    def mark_attendance(self, student_id):
        """Mark attendance with improved error handling and feedback"""
        try:
            current_time = datetime.now()
            date = current_time.strftime("%Y-%m-%d")
            time = current_time.strftime("%H:%M:%S")
            name = self.students[student_id]["name"]
            
            # Thread-safe file access
            with threading.Lock():
                try:
                    # Read existing attendance file
                    df = pd.read_csv(self.attendance_file)
                except (pd.errors.EmptyDataError, pd.errors.ParserError):
                    # Create new DataFrame if file is empty or corrupted
                    df = pd.DataFrame(columns=['Date', 'Time', 'Student ID', 'Name'])
                
                # Check for duplicate attendance
                today_records = df[
                    (df['Date'] == date) & 
                    (df['Student ID'] == student_id)
                ]
                
                if not today_records.empty:
                    self.attendance_status.configure(
                        text=f"{name} already marked present today")
                    return
                
                # Add new record
                new_record = pd.DataFrame({
                    'Date': [date],
                    'Time': [time],
                    'Student ID': [student_id],
                    'Name': [name]
                })
                
                # Save to CSV
                df = pd.concat([df, new_record], ignore_index=True)
                df.to_csv(self.attendance_file, index=False)
                
                # Update GUI with green indicator
                self.attendance_list.insert('', 0, values=(time, student_id, name),
                                           tags=('success',))
                
                # Configure green color for success tag
                self.attendance_list.tag_configure('success', 
                                                   background=self.colors['success'],
                                                   foreground='white')
                
                self.attendance_status.configure(
                    text=f"✓ Marked attendance for {name}",
                    foreground=self.colors['success'])
                
                # Show green success notification
                self.show_success_notification(name, student_id)
                
                # Play success sound
                self.root.bell()
                
                # Reset status color after 2 seconds
                self.root.after(2000, lambda: self.attendance_status.configure(
                    foreground=self.colors['text']))
                
        except Exception as e:
            print(f"Error marking attendance: {str(e)}")
            self.attendance_status.configure(
                text=f"Error marking attendance: {str(e)}",
                foreground=self.colors['error'])

    def show_success_notification(self, name, student_id):
        """Show a green success notification when attendance is marked"""
        try:
            self.success_label.configure(text=f"✓ ATTENDANCE MARKED: {name} ({student_id})")
            self.success_panel.pack(fill='x', pady=(0, 10), before=self.camera_label.master)
            
            # Hide notification after 3 seconds
            def hide_notification():
                self.success_panel.pack_forget()
            
            self.root.after(3000, hide_notification)
        except Exception as e:
            print(f"Error showing notification: {str(e)}")
    
    def get_todays_marked_students(self):
        """Get set of student IDs who have already been marked today"""
        try:
            if not os.path.exists(self.attendance_file):
                return set()
            
            df = pd.read_csv(self.attendance_file)
            today = datetime.now().strftime("%Y-%m-%d")
            today_records = df[df['Date'] == today]
            
            return set(today_records['Student ID'].tolist())
        except Exception as e:
            print(f"Error getting today's marked students: {str(e)}")
            return set()
    
    def update_attendance_status(self, count):
        """Update attendance status label with count"""
        total = len(self.students)
        self.attendance_status.configure(
            text=f"Scanning... {count}/{total} students marked today",
            foreground=self.colors['primary'])
    
    def reset_todays_marks(self):
        """Reset today's marked students to allow re-scanning"""
        if hasattr(self, 'camera_active') and self.camera_active:
            messagebox.showinfo("Info", "Please stop attendance first")
            return
        
        if messagebox.askyesno("Confirm", "Reset today's attendance marks? This allows re-scanning students but doesn't delete records."):
            # Just clear the visual list, data remains in CSV
            self.attendance_list.delete(*self.attendance_list.get_children())
            self.attendance_status.configure(
                text="Ready - All students can be scanned again",
                foreground=self.colors['primary'])
            messagebox.showinfo("Success", "Today's marks reset. Students can be scanned again.")
    
    def generate_daily_report(self):
        if not os.path.exists(self.attendance_file):
            messagebox.showinfo("Info", "No attendance records found")
            return
        
        df = pd.read_csv(self.attendance_file)
        today = datetime.now().strftime("%Y-%m-%d")
        today_df = df[df['Date'] == today]
        
        if len(today_df) == 0:
            messagebox.showinfo("Info", "No attendance records for today")
            return
        
        report_window = tk.Toplevel(self.root)
        report_window.title(f"Attendance Report - {today}")
        report_window.geometry("600x400")
        
        # Create treeview
        tree = ttk.Treeview(report_window, 
                           columns=('Student ID', 'Name', 'Time'),
                           show='headings',
                           height=15)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(report_window, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Setup columns
        for col in ('Student ID', 'Name', 'Time'):
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Add data
        for _, row in today_df.iterrows():
            tree.insert('', 'end', values=(row['Student ID'], row['Name'], row['Time']))
        
        # Pack widgets
        tree.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        scrollbar.pack(side='right', fill='y', pady=10)
    
    def export_to_excel(self):
        """Export attendance records to Excel with error handling"""
        if not os.path.exists(self.attendance_file):
            messagebox.showinfo("Info", "No attendance records found")
            return
        
        try:
            # Get save location
            save_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")]
            )
            
            if save_path:
                # Read CSV
                df = pd.read_csv(self.attendance_file)
                
                # Create Excel writer
                with pd.ExcelWriter(save_path, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name='Attendance')
                    
                    # Auto-adjust columns width
                    worksheet = writer.sheets['Attendance']
                    for idx, col in enumerate(df.columns):
                        max_length = max(df[col].astype(str).apply(len).max(),
                                      len(col))
                        worksheet.column_dimensions[chr(65 + idx)].width = max_length + 2
                
                messagebox.showinfo("Success", "Attendance records exported successfully!")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting to Excel: {str(e)}")
            print(f"Export error: {str(e)}")

    def delete_todays_attendance(self):
        """Delete today's attendance records"""
        if messagebox.askyesno("Confirm", "Are you sure you want to delete today's attendance records?"):
            try:
                # Read the CSV file
                df = pd.read_csv(self.attendance_file)
                
                # Get today's date
                today = datetime.now().strftime("%Y-%m-%d")
                
                # Count records to be deleted
                today_records = df[df['Date'] == today]
                if len(today_records) == 0:
                    messagebox.showinfo("Info", "No attendance records found for today")
                    return
                
                # Remove today's records
                df = df[df['Date'] != today]
                
                # Save the updated DataFrame back to CSV
                df.to_csv(self.attendance_file, index=False)
                
                # Clear the attendance list in the UI if it's showing today's records
                self.attendance_list.delete(*self.attendance_list.get_children())
                
                messagebox.showinfo("Success", f"Deleted {len(today_records)} attendance records for today")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting today's attendance: {str(e)}")
                print(f"Error deleting today's attendance: {str(e)}")

    def clear_all_data(self):
        """Clear all student and attendance data"""
        if messagebox.askyesno("Confirm", "Are you sure you want to delete all student data and attendance records?"):
            try:
                # Clear students directory
                for file in os.listdir(self.students_dir):
                    file_path = os.path.join(self.students_dir, file)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                
                # Clear students.json
                self.students = {}
                self.save_students_data()
                
                # Clear attendance.csv
                df = pd.DataFrame(columns=['Date', 'Time', 'Student ID', 'Name'])
                df.to_csv(self.attendance_file, index=False)
                
                messagebox.showinfo("Success", "All data has been cleared successfully!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error clearing data: {str(e)}")

    def run(self):
        """Start the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = AttendanceSystem()
    app.run()