import cv2
import numpy as np
import time
import pyttsx3
import os

# --- Cấu hình Mô hình và Quyết định ---
TRAINER_FILE = os.path.join('trainer', 'trainer.yml')
FACE_CASCADE_PATH = 'haarcascade_frontalface_default.xml'
CONFIDENCE_THRESHOLD = 83  # Ngưỡng nhận dạng (83% theo logic gốc)

# THAM SỐ QUAN TRỌNG: SỐ LƯỢNG KHUNG HÌNH HỢP LỆ LIÊN TIẾP ĐỂ ĐƯA RA QUYẾT ĐỊNH
VALID_FRAME_COUNT = 15 

# Tải Haar Cascade (Giữ nguyên)
face_classifier = cv2.CascadeClassifier(FACE_CASCADE_PATH)

# Tải mô hình LBPH (Giữ nguyên)
recognizer = cv2.face.LBPHFaceRecognizer_create()
try:
    recognizer.read(TRAINER_FILE)
    print(f"[INFO] Successfully loaded model from: {TRAINER_FILE}")
except cv2.error:
    print(f"\n[ERROR] Model file '{TRAINER_FILE}' not found. Run Model_Trainer.py first.")
    exit()

# Ánh xạ ID sang tên người dùng (Giữ nguyên)
names = {
    1: "User A (ID 1)", 
    2: "User B (ID 2)", 
    99: "Unknown/Stranger"
} 

# --- KHỞI TẠO BỘ ĐẾM THỐNG KÊ & BIẾN TRẠNG THÁI ---
TOTAL_ATTEMPTS = 0
ACCEPTED_COUNT = 0
DENIED_COUNT = 0

# BIẾN TRẠNG THÁI CHO LOGIC QUYẾT ĐỊNH
valid_frames_consecutive = 0
decision_made = False       
decision_time = 0           


# --- Khởi tạo chức năng Nói (Speak) --- (Giữ nguyên)
# ... (Khối code pyttsx3)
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

# --- Hàm Phát hiện và Cắt Khuôn mặt --- (Giữ nguyên)
def face_detector(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_classifier.detectMultiScale(gray, 1.3, 5)

    if len(faces) == 0:
        return img, []
    
    (x, y, w, h) = faces[0]
    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 255), 2)
    roi = img[y:y + h, x:x + w]
    roi = cv2.resize(roi, (200, 200))

    return img, roi


# --- Vòng lặp Nhận dạng và Quyết định ---
cap = cv2.VideoCapture(0)
print("\n[SYSTEM LOG] Starting Real-time Face Recognition...")

last_status = None 
last_log_printed = ""

while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Failed to read frame from webcam.")
        break
        
    image, face = face_detector(frame)
    current_time = time.strftime('%Y-%m-%d %H:%M:%S')
    current_status = "Scanning" 
    log_entry = None 

    # --- LOGIC QUAN TRỌNG: RESET KHI KHÔNG CÓ MẶT ---
    if len(face) == 0:
        if valid_frames_consecutive > 0:
            valid_frames_consecutive = 0
            decision_made = False
        
        # Đặt trạng thái về Scanning (không phải DENIED)
        current_status = "Scanning" 
        cv2.putText(image, "Face Not Found (Scanning)", (200, 450), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        
        # Bỏ qua khối try/except bên dưới và chuyển sang cập nhật thống kê
        pass 

    else: # Khối này chỉ chạy khi khuôn mặt ĐƯỢC PHÁT HIỆN
        try:
            face = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
            id, confidence_value = recognizer.predict(face) 
            confidence_percent = int((1 - (confidence_value) / 300) * 100)
            
            # --- Logic Cấp Quyền: Đếm Khung hình Hợp lệ ---
            if confidence_percent >= CONFIDENCE_THRESHOLD: 
                valid_frames_consecutive += 1 
                
                if valid_frames_consecutive >= VALID_FRAME_COUNT and not decision_made:
                    user_name = names.get(id, f"Unknown ID {id}")
                    current_status = "GRANTED"
                    log_entry = f"[{current_time}] FINAL DECISION: ACCESS GRANTED for {user_name}!"
                    print(log_entry) 
                    speak(f"Access granted for {user_name}.")
                    decision_made = True
                    decision_time = time.time()
                    last_log_printed = log_entry
                
                if not decision_made:
                     cv2.putText(image, f"AUTHENTICATING... ({valid_frames_consecutive}/{VALID_FRAME_COUNT})", (50, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                else:
                     cv2.putText(image, "UNLOCKED", (250, 450), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)


            # --- Logic Từ Chối: Phát hiện mặt nhưng Conf thấp ---
            else:
                if valid_frames_consecutive > 0:
                    valid_frames_consecutive = 0 
                    decision_made = False 
                
                # Chỉ đưa ra quyết định DENIED nếu đã nhìn thấy khuôn mặt đủ lâu mà vẫn không đạt ngưỡng
                if time.time() - decision_time > 0.5 or not decision_made:
                    current_status = "DENIED_LOW_CONF"
                    log_entry = f"[{current_time}] FINAL DECISION: ACCESS DENIED (Low Confidence {confidence_percent}%)"
                    if last_log_printed != log_entry:
                        print(log_entry) 
                        last_log_printed = log_entry
                        
                cv2.putText(image, "LOCKED (Low Conf)", (250, 450), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            # Hiển thị độ tin cậy
            cv2.putText(image, f"Conf: {confidence_percent}%", (100, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        except Exception as e:
            # Xử lý các lỗi khác (ví dụ: lỗi resize ảnh, lỗi LBPH)
            print(f"[ERROR] Processing Error: {e}")
            pass 
        
    # --- Cập nhật Bộ đếm Thống kê ---
    # CHỈ ĐẾM khi trạng thái là GRANTED hoặc DENIED_LOW_CONF (tức là đã tìm thấy mặt)
    if current_status == "GRANTED" or current_status == "DENIED_LOW_CONF":
        
        # Chỉ đếm một lần cho mỗi lần thay đổi trạng thái
        if current_status != last_status:
            TOTAL_ATTEMPTS += 1
            if current_status == "GRANTED":
                ACCEPTED_COUNT += 1
            else:
                DENIED_COUNT += 1
            
            last_status = current_status
    else:
        # Đảm bảo reset last_status khi về trạng thái Scanning/Face Not Found
        last_status = "Scanning" 


    # --- Hiển thị Thống kê trên Cửa sổ ---
    stats_text = f"Total: {TOTAL_ATTEMPTS} | Acc: {ACCEPTED_COUNT} | Den: {DENIED_COUNT}"
    cv2.putText(image, stats_text, (frame.shape[1] - 350, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(image, "Press ESC or 'p' to stop.", (10, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

    cv2.imshow('Face Recognition Log System', image)
    
    # Dừng khi nhấn ESC (27) HOẶC 'p' (112)
    key = cv2.waitKey(1)
    if key == 27 or key == ord('p'):
        break

cap.release()
cv2.destroyAllWindows()

# --- IN THỐNG KÊ CUỐI CÙNG (Giữ nguyên) ---
print("\n--- [SYSTEM SHUTDOWN] ---")
print(f"[FINAL STATS] Total Attempts (Face Detected): {TOTAL_ATTEMPTS}")
print(f"[FINAL STATS] Accepted Recognitions (Access Granted): {ACCEPTED_COUNT}")
print(f"[FINAL STATS] Denied Recognitions (Low Conf): {DENIED_COUNT}")