import cv2
import face_recognition
import numpy as np
import sqlite3
from database_manager import DatabaseManager

class FaceRecognitionSystem:
    def __init__(self):
        self.db = DatabaseManager()
        self.known_face_encodings = []
        self.known_face_names = []
        self.video_capture = cv2.VideoCapture(0)  # Initialize camera early
        self.load_known_faces()
        
    def load_known_faces(self):
        # Load known faces from database
        conn = sqlite3.connect(self.db.db_file)
        cursor = conn.cursor()
        
        cursor.execute("SELECT student_id, name, face_encoding FROM students")
        for row in cursor.fetchall():
            student_id, name, face_encoding = row
            self.known_face_encodings.append(np.frombuffer(face_encoding))
            self.known_face_names.append(name)
        
        conn.close()
    
    def register_new_student(self, student_id, name, image_path):
        # Load and encode the student's face
        image = face_recognition.load_image_file(image_path)
        face_encoding = face_recognition.face_encodings(image)[0]
        
        # Save to database
        self.db.add_student(student_id, name, face_encoding.tobytes())
        self.known_face_encodings.append(face_encoding)
        self.known_face_names.append(name)
    
    def start_recognition(self):
        video_capture = cv2.VideoCapture(0)
        
        while True:
            ret, frame = video_capture.read()
            
            # Find all face locations in the current frame
            face_locations = face_recognition.face_locations(frame)
            face_encodings = face_recognition.face_encodings(frame, face_locations)
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
                name = "Unknown"
                
                if True in matches:
                    first_match_index = matches.index(True)
                    name = self.known_face_names[first_match_index]
                    
                    # Mark attendance
                    self.db.mark_attendance(name)
                
                # Draw rectangle around face
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                
                # Draw name label
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), (0, 255, 0), cv2.FILLED)
                cv2.putText(frame, name, (left + 6, bottom - 6), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
            
            cv2.imshow('Attendance System', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break        
        video_capture.release()
        cv2.destroyAllWindows()
