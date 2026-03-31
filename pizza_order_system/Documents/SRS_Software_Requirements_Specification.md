# SRS - Software Requirements Specification

## 1. Giới thiệu

### 1.1 Mục đích

Tài liệu SRS này cung cấp các yêu cầu chức năng và phi chức năng chi tiết cho hệ thống quản lý đơn đặt hàng Pizza.
Nó giúp nhóm phát triển, nhóm kiểm thử và các bên liên quan hiểu rõ phạm vi, hành vi và tiêu chí chấp nhận của hệ thống.

### 1.2 Phạm vi

Hệ thống là ứng dụng web bán hàng pizza, bao gồm:

- Quản lý người dùng với vai trò: `customer`, `kitchen`, `service`, `delivery`, `manager`.
- Quản lý sản phẩm: pizza, đồ uống, món phụ, topping.
- Giỏ hàng và đặt hàng trực tuyến.
- Xử lý luồng đơn hàng với nhiều trạng thái.
- Quản lý thanh toán và báo cáo doanh thu.
- Dashboard cho nhân viên và quản lý.

### 1.3 Định nghĩa, từ viết tắt và chữ viết tắt

- SRS: Software Requirements Specification
- PDR: Product Requirements Document
- Admin: Quản trị hệ thống
- Staff/Nhân viên: Nhân viên xử lý đơn hàng hoặc quản lý sản phẩm
- Customer/Khách hàng: Người dùng cuối đặt món
- Order: Đơn hàng
- OrderItem: Chi tiết sản phẩm trong đơn
- Cart: Giỏ hàng
- UI: User Interface

### 1.4 Tài liệu tham khảo

- README dự án
- `pizza_order_system/settings.py`
- `apps/users/models.py`
- `apps/products/models.py`
- `apps/orders/models.py`

### 1.5 Tổng quan tài liệu

Tài liệu bao gồm: mô tả chung, yêu cầu chức năng, yêu cầu phi chức năng, yêu cầu giao diện, yêu cầu dữ liệu, kịch bản sử dụng và tiêu chí chấp nhận.

## 2. Mô tả chung

### 2.1 Quan điểm sản phẩm

Hệ thống được xây dựng trên Django, phục vụ như một ứng dụng web server-rendered. Frontend sử dụng Django template với HTML/CSS và JavaScript tối giản.

### 2.2 Các chức năng chính của hệ thống

- Đăng ký, đăng nhập, quản lý hồ sơ người dùng.
- Quản lý sản phẩm: CRUD cho pizza, topping, đồ uống, món phụ.
- Giỏ hàng với số lượng, giá thành và tổng tiền.
- Tạo đơn hàng, lưu trữ chi tiết sản phẩm và trạng thái.
- Báo cáo doanh thu và thống kê sản phẩm bán chạy.

### 2.3 Người dùng mục tiêu

- Khách hàng: mua pizza trực tuyến, quản lý đơn hàng cá nhân.
- Nhân viên phục vụ/bếp/giao hàng: xử lý đơn, cập nhật trạng thái.
- Quản lý/Admin: xem báo cáo, quản lý người dùng và sản phẩm.

### 2.4 Môi trường hoạt động

- Web server chạy Python/Django.
- Cơ sở dữ liệu MySQL.
- Trình duyệt web hiện đại trên desktop hoặc thiết bị di động.
- Nội dung tĩnh được phục vụ từ thư mục `statics/`.

### 2.5 Ràng buộc kỹ thuật

- Sử dụng Django 6.x.
- `AUTH_USER_MODEL = 'users.User'`.
- Template nằm trong `templates/`.
- Static files nằm trong `statics/`.
- Ảnh sản phẩm tải lên trong `media/`.

### 2.6 Giả định và phụ thuộc

- Người dùng có kết nối Internet.
- Hệ thống triển khai trên server hỗ trợ Python và MySQL.
- Giai đoạn 1 không tích hợp cổng thanh toán bên ngoài.
- Dữ liệu sản phẩm được nhập vào thông qua quản lý Admin/Nhân viên.

## 3. Yêu cầu chức năng

### 3.1 Quản lý người dùng (FR-01)

#### 3.1.1 Đăng ký tài khoản (FR-01.1)

- Người dùng phải cung cấp `username`, `email`, `password`.
- Email phải hợp lệ và chưa tồn tại.
- Password phải có tối thiểu 8 ký tự.
- Người dùng mới mặc định có vai trò `customer`.
- Dữ liệu được lưu vào bảng `users_user`.
- Hệ thống hiển thị:
  - Thông báo thành công khi đăng ký thành công.
  - Thông báo lỗi nếu dữ liệu không hợp lệ hoặc email đã tồn tại.

#### 3.1.2 Đăng nhập/Đăng xuất (FR-01.2)

- Hỗ trợ đăng nhập bằng `username` hoặc `email` và `password`.
- Phiên đăng nhập được duy trì bằng session Django.
- Sau đăng xuất, session phải bị huỷ và chuyển về trang đăng nhập.
- Nếu đăng nhập không thành công, hiển thị thông báo lỗi rõ ràng.

#### 3.1.3 Quản lý hồ sơ cá nhân (FR-01.3)

- Người dùng có thể cập nhật `first_name`, `last_name`, `email`, `phone`, `address`, `avatar`.
- Nếu cập nhật avatar, hệ thống cho phép upload ảnh và lưu đường dẫn vào trường `avatar`.
- Hiển thị trạng thái cập nhật thành công hoặc lỗi.

#### 3.1.4 Quản lý vai trò nhân viên (FR-01.4)

- Chỉ Admin/Manager mới có quyền tạo, sửa, xoá nhân viên.
- Nhân viên có vai trò `kitchen`, `service`, `delivery`, `manager`.
- Các trường bắt buộc: `username`, `email`, `role`.
- Nhân viên không thể tự nâng quyền hoặc xóa Admin.

### 3.2 Quản lý sản phẩm (FR-02)

#### 3.2.1 Danh mục sản phẩm (FR-02.1)

- Hệ thống gồm các danh mục như `Pizza`, `Drink`, `Side Dish`, `Topping`.
- Mỗi danh mục được lưu trong bảng `products_category`.
- Tên danh mục phải là duy nhất.

#### 3.2.2 Danh sách và tìm kiếm sản phẩm (FR-02.2)

- Người dùng xem được danh sách sản phẩm theo danh mục.
- Mỗi item hiển thị `code`, `name`, `price`, `image`, `description`, `is_available`.
- Cho phép lọc theo danh mục, trạng thái sẵn có và tìm kiếm theo tên.
- Danh sách chỉ hiển thị sản phẩm có `is_available = True` cho khách hàng.

#### 3.2.3 Chi tiết sản phẩm (FR-02.3)

- Trang chi tiết hiển thị tên, mô tả, hình ảnh, giá, mã sản phẩm.
- Nếu là pizza, hiển thị các kích thước và giá tương ứng (bảng `PizzaSize`).
- Nếu có topping, cho phép hiển thị topping có thể thêm.

#### 3.2.4 CRUD sản phẩm (FR-02.4)

- Admin/Nhân viên có thể tạo, cập nhật, xoá pizza, đồ uống và món phụ.
- Trường dữ liệu:
  - `code` tự sinh theo tiền tố (`PZ`, `DR`, `SD`, `TP`).
  - `name`, `description`, `price`, `stock_quantity`, `is_available`, `image`, `category`.
- Hệ thống xác thực:
  - `name` không được để trống.
  - `price` > 0.
  - `stock_quantity` >= 0.

#### 3.2.5 Quản lý topping (FR-02.5)

- Topping có thể được thêm vào pizza khi chọn sản phẩm.
- Topping lưu trong bảng `products_topping`.
- Topping có trường `price`, `stock_quantity`, `is_available`.

### 3.3 Giỏ hàng (FR-03)

#### 3.3.1 Thêm sản phẩm vào giỏ hàng (FR-03.1)

- Khách hàng có thể thêm pizza, đồ uống, món phụ vào giỏ.
- Mỗi mục giỏ hàng lưu:
  - `product_type`, `pizza`/`drink`/`side_dish`, `size`, `quantity`, `price`, `toppings`.
- Nếu cùng sản phẩm và kích thước đã tồn tại, tăng số lượng.

#### 3.3.2 Quản lý giỏ hàng (FR-03.2)

- Hiển thị danh sách sản phẩm, số lượng, giá đơn vị, tổng tiền.
- Cho phép thay đổi số lượng và xóa mục trong giỏ.
- Nếu số lượng = 0, tự động xóa mục.
- Hiển thị tổng số lượng sản phẩm trên navigation bar bằng `context processor`.

#### 3.3.3 Ràng buộc tồn kho (FR-03.3)

- Không cho phép thêm số lượng vượt quá `stock_quantity` của sản phẩm.
- Nếu tồn kho không đủ, hiển thị cảnh báo.

### 3.4 Đặt hàng (FR-04)

#### 3.4.1 Tạo đơn hàng (FR-04.1)

- Khi khách hàng xác nhận giỏ hàng, tạo `Order` mới.
- `Order` lưu:
  - `customer`, `full_name`, `phone`, `address`, `delivery_method`, `total_price`, `status`.
- `status` ban đầu là `pending`.
- `delivery_method` có giá trị: `delivery`, `pickup`, `dine_in`, `takeaway`.

#### 3.4.2 Lưu chi tiết đơn hàng (FR-04.2)

- Mỗi `OrderItem` lưu:
  - `order`, `product_type`, `pizza`/`drink`/`side_dish`, `size`, `quantity`, `price`, `toppings`.
- Giá tính dựa trên giá sản phẩm, kích thước và topping.
- Tổng tiền `Order.total_price` cần bằng tổng tiền các `OrderItem`.

#### 3.4.3 Xác nhận thanh toán (FR-04.3)

- Hệ thống mô phỏng thanh toán và sau khi thành công cập nhật trạng thái đơn hành.
- Nếu thanh toán thành công, hiển thị trang `payment_success.html`.
- Nếu thất bại, giữ giỏ hàng nguyên trạng và thông báo lỗi.

### 3.5 Quản lý đơn hàng (FR-05)

#### 3.5.1 Xem danh sách đơn hàng (FR-05.1)

- Nhân viên/Admin xem được danh sách đơn hàng.
- Danh sách hiển thị: `id`, `customer`, `status`, `delivery_method`, `total_price`, `created_at`, `updated_at`.
- Có thể lọc theo `status` và `delivery_method`.

#### 3.5.2 Chi tiết đơn hàng (FR-05.2)

- Hiển thị chi tiết thông tin khách hàng, thông tin giao hàng, danh sách sản phẩm và tổng tiền.
- Hiển thị `cancel_reason` nếu đơn bị huỷ.

#### 3.5.3 Cập nhật trạng thái (FR-05.3)

- Nhân viên/Admin có thể thay đổi trạng thái đơn.
- Các trạng thái hợp lệ theo model:`pending`, `confirmed`, `preparing`, `ready`, `shipping`, `completed`, `cancelled`.
- Khi chuyển trạng thái sang `cancelled`, cung cấp lý do huỷ và hiển thị `cancel_reason`.

#### 3.5.4 Phân công nhân viên giao hàng (FR-05.4)

- Có thể gán `delivery_staff` cho đơn hàng.
- Chỉ nhân viên `delivery` mới có quyền nhận đơn.

### 3.6 Báo cáo và Dashboard (FR-06)

#### 3.6.1 Dashboard tổng quan (FR-06.1)

- Hiển thị số đơn hàng, doanh thu tổng, số sản phẩm bán chạy.
- Dành cho Admin/Manager.

#### 3.6.2 Báo cáo doanh thu (FR-06.2)

- Cho phép chọn khoảng thời gian theo ngày hoặc tháng.
- Tính và hiển thị tổng doanh thu, số đơn hàng và số lượng sản phẩm bán được.

#### 3.6.3 Báo cáo sản phẩm bán chạy (FR-06.3)

- Hiển thị danh sách sản phẩm theo số lượng bán giảm dần.
- Bao gồm `product_code`, `product_name`, `quantity_sold`, `revenue`.

## 4. Yêu cầu phi chức năng

### 4.1 Hiệu năng (NFR-01)

- Trang danh sách sản phẩm và chi tiết đơn hàng phải tải trong vòng dưới 2 giây với dữ liệu khoảng 100 sản phẩm và 100 đơn hàng.
- Các truy vấn truy xuất danh sách phải sử dụng select_related/prefetch_related khi cần thiết.

### 4.2 Bảo mật (NFR-02)

- Mật khẩu được mã hóa bằng Django Authentication.
- Thông tin nhạy cảm (password, secret key) không lưu trong mã nguồn.
- Truy cập các chức năng quản lý chỉ dành cho người dùng đã xác thực và có role phù hợp.
- Ngăn chặn CSRF bằng middleware Django.

### 4.3 Độ tin cậy (NFR-03)

- Hệ thống phải xử lý các trường hợp dữ liệu thiếu và lỗi nhập liệu.
- Nếu form không hợp lệ, trả về thông báo cụ thể cho từng trường.
- Các thao tác quan trọng (xóa, cập nhật trạng thái) yêu cầu xác nhận người dùng.

### 4.4 Khả năng sử dụng (NFR-04)

- Giao diện phải trực quan, điều hướng rõ ràng giữa menu, giỏ hàng, thanh toán và quản lý.
- Các nút hành động phải có nhãn rõ ràng.
- Cân nhắc hiển thị thông báo thành công/ lỗi sau mỗi thao tác.

### 4.5 Bảo trì và mở rộng (NFR-05)

- Cấu trúc mã theo module `apps.users`, `apps.products`, `apps.orders`.
- Template và static files được tách biệt theo chức năng.
- Thuộc tính `code` tự động sinh giúp dễ quản lý sản phẩm.

## 5. Yêu cầu giao diện ngoài

### 5.1 Yêu cầu UI cơ bản

- Trang menu hiển thị các sản phẩm theo danh mục.
- Trang chi tiết sản phẩm hiển thị ảnh lớn, mô tả, lựa chọn kích thước và topping.
- Trang giỏ hàng hiển thị tóm tắt sản phẩm và tổng tiền.
- Trang thanh toán yêu cầu nhập thông tin giao hàng và xác nhận phương thức.
- Trang thông báo thanh toán thành công hiển thị số đơn hàng.
- Trang quản lý đơn hàng và dashboard hiển thị dữ liệu tổng quan.

### 5.2 Yêu cầu giao diện lập trình ứng dụng (API)

- Hệ thống không cung cấp API công khai trong giai đoạn này.
- Nếu cần, các thao tác quản lý có thể được mở rộng bằng Django REST Framework sau này.

### 5.3 Yêu cầu báo cáo

- Báo cáo phải có khả năng trích xuất dữ liệu theo khoảng thời gian.
- Báo cáo sản phẩm bán chạy dựa trên tổng số lượng bán ra.

## 6. Yêu cầu dữ liệu

### 6.1 Mô hình dữ liệu chính

- `users_user`: kế thừa `AbstractUser`, bổ sung `role`, `phone`, `address`, `position`, `avatar`.
- `products_category`: phân loại sản phẩm.
- `products_pizza`, `products_drink`, `products_side_dish`, `products_topping`.
- `products_pizzasize`: giá theo kích thước pizza.
- `orders_order`: thông tin đơn hàng, bao gồm `status`, `delivery_method`, `total_price`, `cancel_reason`, `delivery_staff`.
- `orders_orderitem`: chi tiết sản phẩm, số lượng, kích thước, topping.

### 6.2 Quy tắc dữ liệu

- `price` là số thập phân 12,3.
- `stock_quantity` là số nguyên không âm.
- `is_available` chỉ định sản phẩm có thể đặt.
- `Order.total_price` phải bằng tổng `OrderItem.price * quantity`.
- `OrderItem.size` chỉ có giá trị `S`, `M`, `L` khi sản phẩm là `pizza`.

### 6.3 Ràng buộc nghiệp vụ

- Không đặt hàng nếu tồn kho sản phẩm không đủ.
- Nếu đơn hàng huỷ, không cập nhật tồn kho tự động trừ khi xử lý bổ sung.
- `delivery_staff` chỉ được gán cho người dùng `role = delivery`.
- Topping chỉ có thể thêm vào sản phẩm `pizza`.

## 7. Use Case và kịch bản chi tiết

### 7.1 UC-01: Đăng ký / Đăng nhập

- Actor: Khách hàng.
- Tiền điều kiện: Người dùng chưa đăng nhập.
- Dòng chính:
  1. Người dùng mở trang đăng ký.
  2. Nhập `username`, `email`, `password`.
  3. Hệ thống xác thực và tạo tài khoản.
  4. Người dùng đăng nhập vào hệ thống.
- Kết quả: Khách hàng được chuyển đến trang menu.

### 7.2 UC-02: Duyệt menu và thêm vào giỏ hàng

- Actor: Khách hàng.
- Dòng chính:
  1. Khách hàng xem trang menu.
  2. Chọn sản phẩm và kích thước (nếu có).
  3. Thêm sản phẩm vào giỏ.
  4. Xem biểu tượng giỏ hàng cập nhật số lượng.
- Kết quả: Sản phẩm hiển thị trong giỏ và tổng tiền được tính đúng.

### 7.3 UC-03: Đặt hàng và thanh toán

- Actor: Khách hàng.
- Dòng chính:
  1. Mở giỏ hàng.
  2. Kiểm tra số lượng và tổng tiền.
  3. Nhập thông tin giao hàng.
  4. Chọn phương thức giao hàng.
  5. Xác nhận thanh toán.
  6. Hệ thống tạo đơn và hiển thị trang thành công.
- Kết quả: Đơn hàng được lưu với trạng thái `pending` và tổng tiền chính xác.

### 7.4 UC-04: Xử lý đơn hàng

- Actor: Nhân viên/Manager.
- Dòng chính:
  1. Đăng nhập vào trang quản lý đơn hàng.
  2. Xem danh sách đơn đang chờ.
  3. Mở chi tiết đơn.
  4. Thay đổi trạng thái sang `preparing`, `ready`, `shipping`, hoặc `completed`.
- Kết quả: Trạng thái đơn được cập nhật và lịch sử thay đổi được lưu.

### 7.5 UC-05: Quản lý sản phẩm

- Actor: Admin/Nhân viên.
- Dòng chính:
  1. Đăng nhập vào trang quản lý sản phẩm.
  2. Thêm/sửa/xóa sản phẩm.
  3. Cập nhật ảnh, giá, tồn kho và trạng thái.
- Kết quả: Thay đổi được lưu và hiển thị trên trang menu.

### 7.6 UC-06: Tạo báo cáo

- Actor: Admin/Manager.
- Dòng chính:
  1. Truy cập trang báo cáo.
  2. Chọn khoảng thời gian.
  3. Xem số liệu doanh thu và sản phẩm bán chạy.
- Kết quả: Báo cáo đúng dữ liệu từ các đơn hàng.

## 8. Tiêu chí chấp nhận

- Khách hàng có thể đăng ký, đăng nhập, và đặt hàng thành công.
- Giỏ hàng hiển thị chính xác sản phẩm, số lượng và tổng tiền.
- Đơn hàng phải lưu đầy đủ thông tin giao hàng, trạng thái và chi tiết sản phẩm.
- Nhân viên/Admin có thể cập nhật trạng thái đơn và gán nhân viên giao hàng.
- Báo cáo thể hiện doanh thu và sản phẩm bán chạy đúng với dữ liệu đơn.
- Giao diện không gây lỗi khi nhập dữ liệu sai và hiển thị thông báo rõ ràng.

## 10. Phụ lục

### 10.1 Tài liệu liên quan

- PDR: `PDR_Product_Requirement_Document.md`
- README dự án
- Sơ đồ ERD và luồng nghiệp vụ (nếu có sau này)

### 10.2 Tiện ích mở rộng tương lai

- Tích hợp cổng thanh toán thực tế (VNPay, Momo, PayPal).
- Hỗ trợ quản lý khuyến mãi và mã giảm giá.
- Thống kê nâng cao theo nhân viên, khu vực, loại sản phẩm.
