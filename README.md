**Smart Door System Using Facial Recognition**
(Hệ thống Cửa Thông minh sử dụng Công nghệ Nhận diện Khuôn mặt)

**📖 Giới thiệu (Introduction)**
Dự án này là một hệ thống bảo mật lai (Hybrid Architecture) kết hợp giữa khả năng xử lý hình ảnh của máy tính (Laptop) và khả năng điều khiển phần cứng của Vi điều khiển (Arduino).

Hệ thống sử dụng thuật toán LBPH (Local Binary Patterns Histograms) để nhận diện khuôn mặt với độ chính xác cao trong môi trường tài nguyên hạn chế. Đặc biệt, hệ thống tích hợp thuật toán Xác thực Đa khung hình (Multi-frame Verification) để chống lại các nhận diện sai (False Positives) và đảm bảo độ ổn định trước khi kích hoạt mở cửa.

**🚀 Tính năng Chính (Key Features)**
Thu thập Dữ liệu Thông minh: Tự động gán ID người dùng, chế độ chụp chậm (Slow Mode) giúp lấy mẫu đa dạng góc độ.

Huấn luyện Mô hình Cục bộ: Sử dụng thuật toán LBPH, không cần internet, bảo mật dữ liệu người dùng.

Xác thực An toàn (Anti-Glitch): Chỉ mở cửa khi nhận diện đúng người dùng trong 15 khung hình liên tiếp (Consecutive Frames).

Thống kê Thời gian thực: Hiển thị tỉ lệ Chấp nhận (Success Rate) và Từ chối (Denial Rate) ngay trên màn hình.

Giao tiếp Phần cứng: Gửi tín hiệu Serial đến Arduino để điều khiển Servo/Chốt cửa.

**Phần mềm & Thư viện**
Python 3.x

Các thư viện Python cần thiết:

Bash

pip install opencv-python opencv-contrib-python numpy pyttsx3 pyserial pillow

📂 Cấu trúc Dự án (Project Structure)Smart-Door-System/
│
├── face/                       # Thư mục chứa ảnh khuôn mặt (Dataset)
│   ├── User.1.1.jpg
│   └── ...
├── trainer/                    # Thư mục chứa mô hình đã huấn luyện
│   └── trainer.yml
├── haarcascade_frontalface_default.xml  # Bộ phân loại khuôn mặt
│
├── Data_Collector.py           # Bước 1: Thu thập dữ liệu khuôn mặt
├── Model_Trainer.py            # Bước 2: Huấn luyện mô hình LBPH
├── Face_Recognizer_Main.py     # Bước 3: Chương trình chính (Nhận diện & Điều khiển)
│
└── README.md                   # Tài liệu hướng dẫn
🛠️ Hướng dẫn Cài đặt & Sử dụng (Usage Guide)
**Bước 1: Thu thập Dữ liệu Khuôn mặt**
Chạy file Data_Collector.py để tạo cơ sở dữ liệu cho người dùng mới.

Hệ thống sẽ tự động tìm ID tiếp theo (ví dụ: ID 1, ID 2...).

Lưu ý: Hãy di chuyển nhẹ đầu (trái, phải, lên, xuống) để mô hình học được nhiều góc độ.

Bash

python Data_Collector.py
**Bước 2: Huấn luyện Mô hình**
Sau khi thu thập đủ ảnh, chạy file Model_Trainer.py. Hệ thống sẽ đọc toàn bộ ảnh trong thư mục face/ và tạo ra file trainer/trainer.yml.

Bash

python Model_Trainer.py
**Bước 3: Chạy Hệ thống Nhận diện**
Chạy chương trình chính. Webcam sẽ bật lên và bắt đầu quét.

Bash

python Face_Recognizer_Main.py
Mở khóa: Giữ khuôn mặt ổn định trước camera. Hệ thống đếm đủ số khung hình hợp lệ sẽ hiển thị ACCESS GRANTED và gửi tín hiệu mở cửa.

Dừng hệ thống: Nhấn phím ESC hoặc p.

Thống kê: Khi dừng, hệ thống sẽ in báo cáo chi tiết ra màn hình Console.