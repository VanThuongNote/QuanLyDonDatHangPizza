# 🍕 HỆ THỐNG QUẢN LÝ ĐƠN ĐẶT HÀNG PIZZA

## 1. Giới thiệu đề tài

Hệ thống Quản lý Đơn đặt hàng Pizza là một ứng dụng web được xây dựng nhằm hỗ trợ cửa hàng pizza trong việc:

* Quản lý menu pizza
* Tiếp nhận và xử lý đơn đặt hàng của khách hàng
* Quản lý trạng thái đơn hàng
* Quản lý người dùng (Admin, Nhân viên, Khách hàng)

Hệ thống giúp tối ưu hóa quy trình đặt hàng, giảm sai sót thủ công và nâng cao hiệu quả quản lý.

---

## 2. Công nghệ sử dụng

* **Backend**: Python, Django
* **Frontend**: HTML, CSS, JavaScript (Django Template)
* **Cơ sở dữ liệu**: MySQL
* **Quản lý mã nguồn**: Git, GitHub

---

## 3. Chức năng chính

### 👤 Quản lý người dùng

* Đăng nhập / đăng xuất
* Phân quyền người dùng (Admin, Nhân viên, Khách hàng)

### 🍕 Quản lý pizza

* Thêm / sửa / xóa pizza
* Quản lý giá, mô tả và hình ảnh pizza

### 🧾 Quản lý đơn hàng

* Tạo đơn đặt hàng mới
* Cập nhật trạng thái đơn hàng (Chờ xử lý, Đang làm, Hoàn thành, Hủy)
* Xem chi tiết đơn hàng

### 📊 Thống kê (mở rộng)

* Thống kê số lượng đơn hàng
* Thống kê doanh thu theo ngày / tháng

---

## 4. Cấu trúc thư mục dự án (tham khảo)

```text
pizza_order_system/
├── manage.py
├── README.md
├── requirements.txt
├── pizza_order_system/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── users/
│   ├── products/
│   └── orders/
├── templates/
├── static/
└── media/
```

---

## 5. Hướng dẫn tải source code từ GitHub

Clone repository về máy cá nhân:

```bash
git clone https://github.com/QuynhPham204/DACNCNPM-QuanLyDonHang.git
cd DACNCNPM-QuanLyDonHang
```

Sau khi clone, nhánh mặc định là **develop**.

---

## 6. Quy trình làm việc với Git (BẮT BUỘC)

❌ Không code trực tiếp trên nhánh **main**
❌ Không code trực tiếp trên nhánh **develop**
✅ Mỗi thành viên phải tạo nhánh riêng cho từng chức năng

### 6.1 Tạo nhánh mới khi bắt đầu làm việc

Mỗi lần thực hiện task mới, làm theo các bước sau:

```bash
git checkout develop
git pull origin develop
git checkout -b feature/ten-chuc-nang
```

Ví dụ:

```bash
git checkout -b feature/order-pizza
```

### 6.2 Commit và push code

Sau khi hoàn thành chức năng:

```bash
git add .
git commit -m "feat: thêm chức năng đặt pizza"
git push origin feature/ten-chuc-nang
```

### 6.3 Tạo Pull Request

* Truy cập GitHub repository
* Chọn **Pull requests** → **New pull request**
* **Base branch**: develop
* **Compare branch**: feature/ten-chuc-nang
* Ghi mô tả rõ nội dung đã thực hiện
* Chờ leader review và merge

---

## 7. Lưu ý

* Không xóa nhánh **main** và **develop**
* Không commit thông tin nhạy cảm (password, secret key)
* Nếu gặp lỗi Git, báo leader để xử lý

---

### ✅ Vì sao README này phù hợp cho đồ án

* Câu chữ **chuẩn mực – dễ hiểu**
* Phân tách rõ: *giới thiệu – kỹ thuật – hướng dẫn – quy trình*
* Thể hiện rõ **tổ chức dự án và quy trình làm việc nhóm với Git**


## 8. Thứ tự khi pull code (phiên bản rõ ràng, hợp lý)

### 1. Yêu cầu hệ thống

Trước khi chạy project, cần cài đặt:
-   Python \>= 3.10
-   Git
-   MySQL Server
-   MySQL Workbench (khuyến nghị)
Kiểm tra Python:

``` bash
python --version
```

Kiểm tra Git:

``` bash
git --version
```

### 2. Clone project từ GitHub (chỉ làm 1 lần)

``` bash
git clone https://github.com/QuynhPham204/DACNCNPM-QuanLyDonHang.git
cd pizza_order_system
```

### 3. Tạo môi trường ảo (Virtual Environment)

``` bash
python -m venv venv
```

Kích hoạt môi trường ảo (Windows):

``` bash
venv\Scripts\activate
```

Nếu thấy **(venv)** xuất hiện ở đầu dòng lệnh nghĩa là đã kích hoạt
thành công.

### 4. Cài đặt thư viện

``` bash
pip install -r requirements.txt
```

Nếu project chưa có `requirements.txt`:

``` bash
pip freeze > requirements.txt
```

### 5. Cấu hình Database MySQL

Mở file:

    settings.py

Cấu hình database:

``` python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'pizza_db',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

Sau đó tạo database trong MySQL:

``` sql
CREATE DATABASE pizza_db;
```

### 6. Migration Database

``` bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Tạo tài khoản Admin

``` bash
python manage.py createsuperuser
```

Nhập:

-   **Username**
-   **Email** (có thể bỏ trống)
-   **Password**


### 8. Chạy Django Server

``` bash
python manage.py runserver
```

Truy cập:

Trang web:

    http://127.0.0.1:8000/

Trang quản trị:

    http://127.0.0.1:8000/admin/


### 9. Quy trình làm việc nhóm với Git

Pull code mới nhất:

``` bash
git checkout develop
git pull origin develop
```

Tạo branch feature:

``` bash
git checkout -b feature/ten-chuc-nang
```

Ví dụ:

``` bash
git checkout -b feature/login
```

Commit code:

``` bash
git add file-ten-chuc-nang
git commit -m "Add feature"
```

Push lên GitHub:

``` bash
git push origin feature/ten-chuc-nang
```

Sau đó tạo **Pull Request → merge vào develop**


### 10. Quy trình chuẩn khi pull project

Sau khi pull code mới từ GitHub:

``` bash
git pull origin develop
```

Chạy các bước sau:

**1. Kích hoạt môi trường ảo**

``` bash
venv\Scripts\activate
```

**2. Cài lại thư viện**

``` bash
pip install -r requirements.txt
```

**3. Migrate database**

``` bash
python manage.py migrate
```

Nếu có thay đổi models:

``` bash
python manage.py makemigrations
python manage.py migrate
```

**4. Chạy server**

``` bash
python manage.py runserver
```

### 11. Các thư mục quan trọng

pizza_order_system/
│
├── apps/                      # tất cả module
│   ├── users/
│   │   ├── models/
│   │   │   └── user_model.py
│   │   │
│   │   ├── views/
│   │   │   └── user_view.py
│   │   │
│   │   ├── services/
│   │   │   └── user_service.py
│   │   │
│   │   ├── urls.py
│   │   └── admin.py
│   │
│   ├── products/
│   ├── orders/
│   └── payments/
│
├── templates/                 # HTML
│   ├── base.html
│   └── home.html
│
├── static/                    # css js image
│   ├── css
│   ├── js
│   └── images
│
├── pizza_order_system/        # config project
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── manage.py
└── requirements.txt

### 12. Các file không được push lên Git

Thêm vào `.gitignore`:

    venv/
    __pycache__/
    *.pyc
    db.sqlite3
    .env


### 13. Lưu ý

-   Luôn **git pull trước khi code**
-   Không push thư mục **venv**
-   Sau khi pull code nên chạy lại:

``` bash
pip install -r requirements.txt
python manage.py migrate
```