from face_recognition_system import FaceRecognitionSystem

def main():
    face_system = FaceRecognitionSystem()
    
    while True:
        print("\nAttendance System Menu:")
        print("1. Register New Student")
        print("2. Start Attendance")
        print("3. Exit")
        
        choice = input("Enter your choice (1-3): ")
        
        if choice == "1":
            student_id = input("Enter student ID: ")
            name = input("Enter student name: ")
            image_path = input("Enter path to student's image: ")
            
            try:
                face_system.register_new_student(student_id, name, image_path)
                print(f"Successfully registered {name}")
            except Exception as e:
                print(f"Error registering student: {str(e)}")
                
        elif choice == "2":
            print("Starting face recognition (Press 'q' to quit)")
            face_system.start_recognition()
            
        elif choice == "3":
            print("Exiting...")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 