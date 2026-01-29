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
