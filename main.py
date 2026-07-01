import os
import sys
import time
import pickle
import cv2
import numpy as np
import face_recognition
import tkinter as tk
from tkinter import simpledialog

from attendance_marker import AttendanceMarker
from face_encoder import encode_faces
from utils import setup_directories, generate_attendance_report

def main():
    # Make sure workspace directories exist
    setup_directories()
    
    encodings_path = 'encodings/encodings.pickle'
    
    # Check if encoding pickle file exists
    if not os.path.exists(encodings_path):
        print("[WARNING] Encodings file not found at " + encodings_path)
        print("[INFO] Checking if there are images in 'dataset/' to auto-generate encodings...")
        if os.path.exists('dataset') and len(os.listdir('dataset')) > 0:
            print("[INFO] Dataset images found. Auto-generating encodings...")
            encode_faces()
        else:
            print("[ERROR] No known faces found! Please place some images (e.g. Alice.jpg) in the 'dataset/' folder.")
            print("[INFO] You can also add people dynamically by pressing 'n' while the video window is active.")
            # We will initialize empty encodings so the app doesn't crash on start
            data = {"encodings": [], "names": []}
            os.makedirs('encodings', exist_ok=True)
            with open(encodings_path, 'wb') as f:
                pickle.dump(data, f)

    # Load known encodings
    try:
        with open(encodings_path, 'rb') as f:
            data = pickle.load(f)
        known_encodings = data.get("encodings", [])
        known_names = data.get("names", [])
        print(f"[INFO] Loaded {len(known_names)} face profiles successfully.")
    except Exception as e:
        print(f"[ERROR] Failed to load encodings: {e}")
        known_encodings = []
        known_names = []

    # Initialize Attendance Marker
    marker = AttendanceMarker()
    
    # Initialize Camera capture
    print("[INFO] Initializing webcam...")
    video_capture = cv2.VideoCapture(0)
    
    if not video_capture.isOpened():
        print("[WARNING] Could not open webcam (index 0).")
        print("[INFO] Starting in SIMULATION mode with a virtual video feed.")
        print("[INFO] Place a face image in front of a webcam or connect one to use real-time detection.")
        simulation_mode = True
    else:
        simulation_mode = False

    # Optimization: process alternate frames to save CPU
    process_this_frame = True
    
    # Track variables for face drawing
    face_locations = []
    face_encodings = []
    face_names = []
    
    # Setup Tkinter root for the dynamic "Add Person" popup
    root = tk.Tk()
    root.withdraw()  # Keep the main tk window hidden

    # Variables for FPS calculation
    prev_frame_time = time.time()
    fps = 0

    print("\n=== Real-time Attendance System Started ===")
    print("Controls:")
    print("  [q] - Quit application")
    print("  [r] - Reset today's attendance (logs will be backed up)")
    print("  [s] - Show/Print current attendance report in console")
    print("  [n] - Add/Register new person from camera feed")
    print("===========================================\n")

    while True:
        if simulation_mode:
            # Generate a test/simulation frame
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "Webcam Simulation Mode (No Camera Found)", (30, 80), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(frame, "Connect a webcam to use the live system", (30, 120), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            cv2.putText(frame, "Press 'n' to simulate adding a person via file dialog", (30, 160), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            cv2.putText(frame, f"Marked Today: {marker.get_marked_count()}", (30, 240), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        else:
            # Grab a single frame of video
            ret, frame = video_capture.read()
            if not ret:
                print("[ERROR] Failed to grab frame from webcam. Exiting...")
                break

        # Calculate FPS
        current_time = time.time()
        fps_diff = current_time - prev_frame_time
        if fps_diff > 0:
            fps = 1 / fps_diff
        prev_frame_time = current_time

        # Process frame
        if not simulation_mode:
            # Resize frame to 1/4 size for faster face recognition processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            # Convert BGR (OpenCV format) to RGB (face_recognition format)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            # Process only alternate frames
            if process_this_frame:
                # Find all face locations and encodings in current frame
                face_locations = face_recognition.face_locations(rgb_small_frame)
                face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

                face_names = []
                for face_encoding in face_encodings:
                    name = "Unknown"
                    if len(known_encodings) > 0:
                        # Compare face with known encodings
                        matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.6)
                        face_distances = face_recognition.face_distance(known_encodings, face_encoding)
                        
                        best_match_index = np.argmin(face_distances)
                        if matches[best_match_index]:
                            name = known_names[best_match_index]
                            
                            # Mark attendance
                            marker.mark_present(name)

                    face_names.append(name)

            process_this_frame = not process_this_frame

            # Display the results
            for (top, right, bottom, left), name in zip(face_locations, face_names):
                # Scale back up since we processed a 1/4 size frame
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4

                # Determine color (Green for recognized, Red for Unknown)
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)

                # Draw a box around the face
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

                # Draw a label with a name above the face
                cv2.rectangle(frame, (left, top - 35), (right, top), color, cv2.FILLED)
                cv2.putText(frame, name, (left + 6, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Overlay HUD (Heads-Up Display) information
        # 1. Background bar for HUD
        cv2.rectangle(frame, (0, 0), (640, 40), (45, 45, 45), cv2.FILLED)
        
        # 2. Status details
        cv2.putText(frame, f"FPS: {int(fps)}", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        cv2.putText(frame, f"Marked: {marker.get_marked_count()}", (120, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(frame, "[Q] Quit | [R] Reset | [S] Report | [N] Add Person", (250, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        # Show the video window
        cv2.imshow('Automated Attendance System - Face Recognition', frame)

        # Keyboard event handling
        key = cv2.waitKey(1) & 0xFF
        
        # 1. Quit
        if key == ord('q'):
            print("[INFO] Quitting Attendance System...")
            break
            
        # 2. Reset Attendance
        elif key == ord('r'):
            marker.reset_attendance()
            
        # 3. Print Report
        elif key == ord('s'):
            print("\nGenerating current attendance session report...")
            generate_attendance_report(marker.date_str)
            
        # 4. Add new person dynamically
        elif key == ord('n'):
            print("[INFO] Add New Person triggered.")
            # Request name input from user using Tkinter input dialog
            new_name = simpledialog.askstring("Add New Person", "Enter full name of the person:")
            
            if new_name:
                # Sanitize name
                new_name = new_name.strip().replace(" ", "_")
                if not new_name:
                    print("[WARNING] Invalid name entered.")
                    continue
                
                target_image_path = f"dataset/{new_name}.jpg"
                
                if simulation_mode:
                    # In simulation mode, ask user to select an image file to copy to the dataset
                    from tkinter import filedialog
                    img_file = filedialog.askopenfilename(
                        title="Select Face Image to Register",
                        filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
                    )
                    if img_file:
                        try:
                            import shutil
                            shutil.copy(img_file, target_image_path)
                            print(f"[SUCCESS] Copied selected file to: {target_image_path}")
                            # Re-encode and reload
                            encode_faces()
                            with open(encodings_path, 'rb') as f:
                                data = pickle.load(f)
                            known_encodings = data.get("encodings", [])
                            known_names = data.get("names", [])
                            print(f"[INFO] Reloaded encodings. Profiles registered: {len(known_names)}")
                        except Exception as e:
                            print(f"[ERROR] Failed to save simulated profile: {e}")
                else:
                    # In real-time mode, check if we currently detect a face in the frame
                    if len(face_locations) == 1:
                        # Grab the coordinates
                        top, right, bottom, left = face_locations[0]
                        # Scale coordinates back up
                        top *= 4
                        right *= 4
                        bottom *= 4
                        left *= 4
                        
                        # Pad the crop area slightly
                        height, width, _ = frame.shape
                        pad = 20
                        top_crop = max(0, top - pad)
                        bottom_crop = min(height, bottom + pad)
                        left_crop = max(0, left - pad)
                        right_crop = min(width, right + pad)
                        
                        # Crop the face image
                        face_crop = frame[top_crop:bottom_crop, left_crop:right_crop]
                        
                        # Save the cropped face image
                        cv2.imwrite(target_image_path, face_crop)
                        print(f"[SUCCESS] Saved captured face to {target_image_path}")
                        
                        # Recompute encodings dynamically!
                        print("[INFO] Re-encoding dataset...")
                        encode_faces()
                        
                        # Reload the pickle encodings in memory
                        with open(encodings_path, 'rb') as f:
                            data = pickle.load(f)
                        known_encodings = data.get("encodings", [])
                        known_names = data.get("names", [])
                        print(f"[INFO] Loaded new encodings. Profiles registered: {len(known_names)}")
                    elif len(face_locations) == 0:
                        print("[WARNING] No face detected in frame. Please stand in front of the camera and try again.")
                    else:
                        print("[WARNING] Multiple faces detected in frame. Please ensure only one person is in front of the camera to register.")

    # Cleanup
    if not simulation_mode:
        video_capture.release()
    cv2.destroyAllWindows()
    print("[INFO] Attendance log file finalized.")
    print("[INFO] Running end-of-session report:")
    generate_attendance_report(marker.date_str)

if __name__ == '__main__':
    main()
