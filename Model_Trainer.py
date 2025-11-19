import cv2
import numpy as np
import os
from os import listdir
from os.path import isfile, join
from PIL import Image 

# --- Cấu hình Đường dẫn ---
# Thay đổi đường dẫn này nếu thư mục 'face' của bạn nằm ở vị trí khác
DATA_DIR = 'face'
TRAINER_DIR = 'trainer'
TRAINER_FILE = os.path.join(TRAINER_DIR, 'trainer.yml')

# Tạo thư mục trainer nếu chưa tồn tại
if not os.path.exists(TRAINER_DIR):
    os.makedirs(TRAINER_DIR)

# Khởi tạo bộ nhận dạng LBPH (Local Binary Patterns Histograms)
# LBPH được chọn vì yêu cầu tài nguyên tính toán thấp hơn so với deep neural networks[cite: 59].
# Sửa dòng này: Quay về grid 8x8, nhưng giữ radius=2 hoặc 3 để chống nhiễu
recognizer = cv2.face.LBPHFaceRecognizer_create(radius=1, neighbors=8, grid_x=8, grid_y=8)
def get_images_and_labels(path):
    """
    Quét thư mục dữ liệu, trích xuất ID từ tên file, và trả về 
    danh sách ảnh khuôn mặt (samples) và nhãn (labels/IDs).
    """
    try:
        # Lấy danh sách tất cả các file ảnh trong thư mục
        image_paths = [join(path, f) for f in listdir(path) if isfile(join(path, f))]
    except FileNotFoundError:
        print(f"[ERROR] Directory not found: {path}. Check your DATA_DIR path.")
        return [], []

    face_samples = []
    ids = []
    
    for image_path in image_paths:
        # Đảm bảo chỉ xử lý các file có định dạng chuẩn (ví dụ: User.ID.Count.jpg)
        if 'User.' not in os.path.basename(image_path):
            continue 

        # Đọc ảnh, chuyển sang dạng grayscale (L)
        try:
            pil_img = Image.open(image_path).convert('L')
        except Exception as e:
            print(f"[WARN] Could not open or process image {image_path}: {e}")
            continue

        img_numpy = np.array(pil_img, 'uint8')
        
        # Trích xuất ID từ tên file (Phần tử thứ 1 sau khi tách bằng dấu '.')
        # Ví dụ: User.1.0.jpg -> ID=1
        try:
            id = int(os.path.basename(image_path).split(".")[1])
        except IndexError:
            print(f"[WARN] Filename format error: {image_path}. Skipping.")
            continue
        
        face_samples.append(img_numpy)
        ids.append(id)
        
    return face_samples, ids

# --- Quá trình Huấn luyện Chính ---
print(f"[INFO] Scanning for face samples in: {DATA_DIR}...")
face_samples, ids = get_images_and_labels(DATA_DIR)

if not face_samples:
    print("[ERROR] No valid face samples found. Please run the Data Collector first.")
    exit()

# Bắt đầu huấn luyện
print(f"[INFO] Training model with {len(face_samples)} samples from {len(np.unique(ids))} unique users...")

# Huấn luyện mô hình
recognizer.train(face_samples, np.array(ids))

# Lưu mô hình đã huấn luyện
recognizer.write(TRAINER_FILE) 

print(f"\n[INFO] Training complete!")
print(f"[INFO] {len(np.unique(ids))} unique users trained.")
print(f"[INFO] Model saved successfully to: {TRAINER_FILE}")