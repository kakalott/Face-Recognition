import cv2
import pyttsx3
import numpy as np
import os
import time  # Thêm thư viện time
from os import listdir
from os.path import isfile, join

# --- 1. Thiết lập Cấu hình ---
DATA_DIR = "face/" 
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

SAMPLE_COUNT = 100 
# Thời gian chờ giữa mỗi lần lưu ảnh (tính bằng giây)
# 0.5 giây = 2 ảnh/giây. Tổng thời gian chụp ~50 giây.
SAVE_DELAY = 0.1 

FACE_CASCADE_PATH = 'haarcascade_frontalface_default.xml'
face_classifier = cv2.CascadeClassifier(FACE_CASCADE_PATH)

# --- 2. Hàm Tự động Lấy ID mới ---
def get_next_user_id(data_dir):
    existing_ids = set()
    try:
        for filename in listdir(data_dir):
            if filename.startswith("User.") and filename.endswith(".jpg"):
                try:
                    parts = filename.split('.')
                    if len(parts) >= 2:
                        user_id = int(parts[1])
                        existing_ids.add(user_id)
                except ValueError:
                    continue
    except FileNotFoundError:
        return 1
    if existing_ids:
        return max(existing_ids) + 1
    else:
        return 1

# --- 3. Khởi tạo Text-to-Speech ---
try:
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    engine.setProperty("voice", voices[0].id)
    engine.setProperty("rate", 140)
    engine.setProperty("volume", 1000)
    def speak(audio):
        engine.say(audio)
        engine.runAndWait()
except Exception:
    def speak(audio): pass

# --- 4. Hàm Phát hiện ---
def face_extractor(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_classifier.detectMultiScale(gray, 1.3, 5)
    if len(faces) == 0:
        return None, None
    (x, y, w, h) = faces[0]
    cropped_face = img[y:y+h, x:x+w]
    return cropped_face, (x, y, w, h)

# --- 5. Chương trình Chính ---
user_id = get_next_user_id(DATA_DIR)
cap = cv2.VideoCapture(0)
count = 0 

# Biến lưu thời gian lần cuối lưu ảnh
last_save_time = 0 

print(f"\n[INFO] Auto-assigned User ID: {user_id}")
print(f"[INFO] Starting Slow Collection mode. Move your head slightly between shots!")
speak(f"Starting collection for user {user_id}. Please move your head slowly.")

while True:
    ret, frame = cap.read()
    if not ret:
        break
        
    cropped_face, coords = face_extractor(frame)
    current_time = time.time()
    
    if cropped_face is not None:
        (x, y, w, h) = coords
        
        # --- LOGIC LÀM CHẬM ---
        # Chỉ lưu nếu thời gian hiện tại cách lần lưu trước lớn hơn SAVE_DELAY
        if current_time - last_save_time >= SAVE_DELAY:
            count += 1
            last_save_time = current_time # Cập nhật thời gian lưu
            
            face = cv2.resize(cropped_face, (200, 200))
            face = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
            file_name_path = os.path.join(DATA_DIR, f"User.{user_id}.{count}.jpg") 
            cv2.imwrite(file_name_path, face)
            
            # Hiệu ứng nháy viền xanh khi lưu thành công
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 4)
            print(f"[LOG] Saved sample {count}/{SAMPLE_COUNT}")
            
        else:
            # Trong thời gian chờ, vẽ viền vàng (Chờ đợi)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 255), 2)
            # Hiển thị thanh thời gian chờ (Visual feedback)
            time_left = SAVE_DELAY - (current_time - last_save_time)
            if time_left > 0:
                cv2.putText(frame, "Wait...", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)

        # Hiển thị tiến độ
        cv2.putText(frame, f"Sample: {count}/{SAMPLE_COUNT}", (50, 50), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)

    else:
        cv2.putText(frame, "Face Not Found", (250, 450), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Slow Data Collector", frame)
    
    if cv2.waitKey(1) == 13 or count >= SAMPLE_COUNT:
        break

cap.release()
cv2.destroyAllWindows()

if count >= SAMPLE_COUNT:
    print(f"\n[INFO] Successfully collected {count} diverse samples!")
    speak("Collection complete.")