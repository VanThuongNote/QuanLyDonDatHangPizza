# PDR - Product Requirements Document

## 1. Tổng quan dự án

Tên dự án: **Hệ thống quản lý đơn đặt hàng Pizza**

Mục tiêu: Xây dựng ứng dụng web cho cửa hàng pizza nhằm quản lý menu, tiếp nhận và xử lý đơn hàng, theo dõi trạng thái đơn hàng, quản lý người dùng và tạo báo cáo kinh doanh.

Công nghệ chính:

- Backend: Python, Django
- Frontend: Django Template (HTML/CSS/JavaScript)
- Cơ sở dữ liệu: MySQL

## 2. Mục tiêu sản phẩm

- Hỗ trợ khách hàng đặt món trực tuyến.
- Giúp quản lý sản phẩm pizza, đồ uống và topping.
- Quản lý đơn hàng và theo dõi trạng thái xử lý.
- Phân quyền người dùng rõ ràng: Admin, Nhân viên, Khách hàng.
- Cung cấp dashboard quản lý và báo cáo doanh thu, sản phẩm bán chạy.

## 3. Phạm vi tính năng

### 3.1. Quản lý người dùng

- Đăng ký tài khoản khách hàng.
- Đăng nhập / đăng xuất.
- Sửa hồ sơ cá nhân.
- Quản lý nhân viên và phân quyền.
- Chỉ admin mới có quyền thêm/sửa/xóa nhân viên.

### 3.2. Quản lý sản phẩm

- Hiển thị danh mục sản phẩm pizza và đồ uống.
- Xem chi tiết sản phẩm.
- Thêm/sửa/xóa sản phẩm (Admin/Nhân viên có quyền quản lý).
- Quản lý hình ảnh, giá, mô tả và loại sản phẩm.

### 3.3. Giỏ hàng và đặt hàng

- Thêm sản phẩm vào giỏ hàng.
- Hiển thị số lượng sản phẩm trong giỏ hàng.
- Xem và chỉnh sửa giỏ hàng.
- Xác nhận đặt hàng.
- Hệ thống lưu trữ thông tin đơn hàng và chi tiết sản phẩm.

### 3.4. Quản lý đơn hàng

- Hiển thị danh sách đơn hàng.
- Cập nhật trạng thái đơn hàng: Chờ xử lý, Đang làm, Hoàn thành, Hủy.
- Xem chi tiết đơn hàng.
- Lập báo cáo trạng thái đơn.

### 3.5. Thanh toán

- Giao diện thanh toán cho khách hàng.
- Xác nhận thanh toán thành công.
- Lưu trạng thái thanh toán của đơn hàng.

### 3.6. Dashboard và báo cáo

- Dashboard quản lý cho nhân viên/quản lý.
- Báo cáo doanh thu theo ngày/tháng.
- Báo cáo sản phẩm bán chạy.

## 4. Phân loại người dùng và quyền hạn

### 4.1. Khách hàng

- Xem menu sản phẩm.
- Thêm sản phẩm vào giỏ hàng.
- Thanh toán đơn hàng.
- Xem lịch sử đơn hàng.
- Chỉnh sửa hồ sơ cá nhân.

### 4.2. Nhân viên

- Quản lý sản phẩm.
- Xem và xử lý đơn hàng.
- Cập nhật trạng thái đơn hàng.
- Truy cập dashboard và báo cáo (nếu được phân quyền).

### 4.3. Admin

- Toàn quyền với hệ thống.
- Quản lý người dùng, nhân viên.
- Quản lý sản phẩm và đơn hàng.
- Xem báo cáo doanh thu và sản phẩm bán chạy.

## 5. Yêu cầu chức năng chi tiết

### 5.1. Đăng nhập và phân quyền

- Hệ thống phải hỗ trợ đăng nhập bằng email/username và mật khẩu.
- Phân biệt quyền Admin, Staff, Customer.
- Chỉ người dùng đăng nhập mới truy cập được phần quản lý.

### 5.2. Quản lý sản phẩm

- Danh sách sản phẩm hiển thị tên, giá, ảnh, mô tả.
- Cho phép phân loại sản phẩm theo pizza, đồ uống, topping.
- Cho phép tìm kiếm và lọc sản phẩm.
- Hỗ trợ tải ảnh sản phẩm.

### 5.3. Giỏ hàng & đặt hàng

- Giỏ hàng giữ trạng thái trong phiên làm việc của người dùng.
- Hỗ trợ thêm, giảm, xoá sản phẩm trong giỏ.
- Hiển thị tổng tiền, số lượng.
- Sau khi đặt hàng, tạo đơn hàng với trạng thái ban đầu.

### 5.4. Xử lý đơn hàng

- Danh sách đơn hàng hiển thị trạng thái, tổng tiền, thời gian.
- Cho phép thay đổi trạng thái đơn hàng.
- Cập nhật trạng thái theo luồng thực tế: Chờ xử lý -> Đang làm -> Hoàn thành / Hủy.

### 5.5. Thanh toán

- Giao diện thanh toán đơn giản.
- Xác nhận thanh toán thành công và dẫn về trang thông báo.
- Lưu trạng thái thanh toán của đơn hàng.

### 5.6. Báo cáo

- Báo cáo doanh thu theo khoảng thời gian.
- Báo cáo sản phẩm bán chạy dựa trên số lượng bán.
- Dashboard thể hiện các chỉ số kinh doanh cơ bản.

## 6. Yêu cầu phi chức năng

- Giao diện dễ sử dụng, responsive cơ bản.
- Tốc độ tải trang phù hợp với ứng dụng web nhỏ.
- Bảo mật thông tin người dùng và password.
- Quản lý ảnh và tệp tĩnh đúng cách.
- Hỗ trợ đa nền tảng trình duyệt phổ biến.

## 7. Ràng buộc kỹ thuật

- Dự án sử dụng Django 6.x.
- Dùng cơ sở dữ liệu MySQL.
- Static files từ thư mục `statics/`.
- Template nằm trong `templates/`.
- Media files nếu có sẽ đặt trong `media/`.
- Mô hình người dùng tùy chỉnh: `AUTH_USER_MODEL = 'users.User'`.

## 8. Luồng chính của người dùng

1. Khách hàng truy cập trang menu.
2. Chọn sản phẩm và thêm vào giỏ hàng.
3. Mở giỏ hàng, xác nhận thông tin và thanh toán.
4. Khách hàng xem trạng thái đơn hàng và lịch sử đơn.
5. Nhân viên/Admin xem danh sách đơn, thay đổi trạng thái đơn hàng.
6. Admin xem báo cáo doanh thu và sản phẩm bán chạy.

## 9. Phụ lục

### 9.1. Các module chính

- `apps.users`: quản lý người dùng và xác thực.
- `apps.products`: quản lý menu, sản phẩm, pizza, đồ uống.
- `apps.orders`: quản lý giỏ hàng, đơn đặt hàng, báo cáo.
- `pizza_order_system`: cấu hình Django, router, cài đặt chung.

### 9.2. Tài liệu cần chuẩn bị thêm

- Sơ đồ luồng nghiệp vụ.
- Sơ đồ thực thể dữ liệu (ERD).
- Chi tiết giao diện cho các trang chính.
- Kịch bản kiểm thử chức năng.
