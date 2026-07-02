import os
import cv2
import numpy as np
from typing import Optional, Tuple, List

DATASET_DIR = "dataset"
MODEL_PATH = "lbph_model.yml"
LABELS_PATH = "lbph_labels.npy"


def ensure_dirs():
    os.makedirs(DATASET_DIR, exist_ok=True) # Ne asiguram ca exista folderul dataset


def get_face_cascade():
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml" # Folosim detectorul Haar Cascade
    return cv2.CascadeClassifier(cascade_path)


def extract_face_gray(frame_bgr, face_cascade, size=(160, 160)) -> Optional[np.ndarray]:
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80))

    if len(faces) == 0:
        return None

    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    face = gray[y:y+h, x:x+w]
    face = cv2.resize(face, size)
    return face


def enroll_samples(driver_id: str, num_samples: int = 25, camera_index: int = 0): # Colectarea de mostre ale fetei
    ensure_dirs()
    driver_dir = os.path.join(DATASET_DIR, driver_id)
    os.makedirs(driver_dir, exist_ok=True)

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError("Nu se poate deschide camera. Verifica permisiunile.")

    cascade = get_face_cascade()
    saved = 0

    print("Apasa SPACE pentru a salva mostre. ESC pentru a iesi.")

    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame, 1)
        if not ret:
            continue

        face = extract_face_gray(frame, cascade)

        display = frame.copy()
        if face is not None:
            cv2.putText(display, f"Saved {saved}/{num_samples}", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        else:
            cv2.putText(display, "No face detected", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        cv2.imshow("Enroll Driver", display)
        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break

        if key == 32 and face is not None:
            saved += 1
            out_path = os.path.join(driver_dir, f"{saved:03d}.png")
            cv2.imwrite(out_path, face)

            if saved >= num_samples:
                break

    cap.release()
    cv2.destroyAllWindows()
    return saved


def load_training_data() -> Tuple[List[np.ndarray], List[int], List[str]]:
    ensure_dirs()
    driver_ids = sorted([
        d for d in os.listdir(DATASET_DIR)
        if os.path.isdir(os.path.join(DATASET_DIR, d))
    ])

    faces = []
    labels = []

    for label_int, did in enumerate(driver_ids):
        folder = os.path.join(DATASET_DIR, did)
        for fn in os.listdir(folder):
            if fn.lower().endswith(".png"):
                img = cv2.imread(os.path.join(folder, fn), cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    faces.append(img)
                    labels.append(label_int)

    return faces, labels, driver_ids


def train_and_save_model(): # Se antreneaza modelul si se salveaza in model_path
    faces, labels, driver_ids = load_training_data()

    if len(faces) < 10:
        raise RuntimeError("Prea putine mostre pentru antrenare.")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(labels))
    recognizer.save(MODEL_PATH)
    np.save(LABELS_PATH, np.array(driver_ids, dtype=object))

    print("Model LBPH salvat.")


def load_model(): # Citirea modelului din fisier
    if not os.path.exists(MODEL_PATH) or not os.path.exists(LABELS_PATH):
        return None, None

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_PATH)
    driver_ids = np.load(LABELS_PATH, allow_pickle=True).tolist()
    return recognizer, driver_ids

# Se calculeaza distanta dintre histogramele invatate si cele curente

def predict_driver_id_with_model(recognizer, driver_ids, frame_bgr, threshold_conf: float = 70.0):
    cascade = get_face_cascade()
    face = extract_face_gray(frame_bgr, cascade)
    if face is None:
        return None, 999.0

    label_int, conf = recognizer.predict(face)
    conf = float(conf)

    if 0 <= label_int < len(driver_ids) and conf <= threshold_conf:
        return driver_ids[label_int], conf
    
    return None, conf