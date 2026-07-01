import os
import pickle
import face_recognition
from utils import setup_directories

def encode_faces(dataset_dir='dataset', encodings_path='encodings/encodings.pickle'):
    """
    Scans the dataset directory for images of known persons,
    computes face encodings, and saves them to a pickle file.
    """
    # Ensure directories are created
    setup_directories()
    
    known_encodings = []
    known_names = []
    
    image_extensions = ('.jpg', '.jpeg', '.png')
    
    if not os.path.exists(dataset_dir):
        print(f"[ERROR] Dataset directory '{dataset_dir}' does not exist.")
        return
        
    files = [f for f in os.listdir(dataset_dir) if f.lower().endswith(image_extensions)]
    
    if not files:
        print(f"[WARNING] No images found in dataset directory '{dataset_dir}'.")
        print("[TIP] Please place face images named 'PersonName.jpg' in the dataset/ folder and run again.")
        return

    print(f"[INFO] Found {len(files)} image files. Starting encoding process...")
    
    for filename in files:
        # Get person's name from file name
        name = os.path.splitext(filename)[0]
        image_path = os.path.join(dataset_dir, filename)
        
        try:
            # Load the image file
            image = face_recognition.load_image_file(image_path)
            
            # Find face encodings (using default hog model)
            encodings = face_recognition.face_encodings(image)
            
            if len(encodings) > 0:
                # Use the first face found in the image
                encoding = encodings[0]
                known_encodings.append(encoding)
                known_names.append(name)
                print(f"[SUCCESS] Encoded face for: {name}")
                if len(encodings) > 1:
                    print(f"[WARNING] Multiple faces detected in {filename}. Only the first face was encoded.")
            else:
                print(f"[ERROR] No face detected in {filename}. Skipping this person.")
                
        except Exception as e:
            print(f"[ERROR] Could not process {filename}: {e}")

    # Save encodings to file
    if known_encodings:
        data = {"encodings": known_encodings, "names": known_names}
        encodings_dir = os.path.dirname(encodings_path)
        if not os.path.exists(encodings_dir):
            os.makedirs(encodings_dir)
            
        with open(encodings_path, 'wb') as f:
            pickle.dump(data, f)
        print(f"[INFO] Encodings saved successfully to {encodings_path}")
        print(f"[INFO] Total encoded profiles: {len(known_names)}")
    else:
        print("[ERROR] No face encodings were generated. Pickle file was not created.")

if __name__ == '__main__':
    encode_faces()
