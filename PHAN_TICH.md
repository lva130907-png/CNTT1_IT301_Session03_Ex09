# PHÂN TÍCH VÀ TRIỂN KHAI CODE – VNPAY RECONCILIATION CLI

## 1. Input / Output

- **Input:** Hai sổ giao dịch của hệ thống và ngân hàng, mỗi giao dịch gồm mã giao dịch và số tiền
- **Output:** Số lượng giao dịch, tổng tiền của mỗi sổ và kết quả đối soát gồm ba nhóm

Ba nhóm kết quả đối soát:

- Giao dịch chỉ có ở hệ thống
- Giao dịch chỉ có ở ngân hàng
- Giao dịch có cùng mã nhưng khác số tiền

## 2. Luồng chương trình

- Khởi tạo hai sổ giao dịch bằng `make_books()`
- Hiển thị menu chính gồm 5 chức năng
- Chọn chức năng xem tổng số giao dịch và tổng tiền
- Chọn sổ, nhập mã và số tiền để thêm giao dịch
- Chọn một trong hai giải pháp để đối soát
- Đo thời gian chạy của hai giải pháp với các kích thước dữ liệu khác nhau
- Chọn thoát để kết thúc chương trình

## 3. Triển khai các chức năng

**Hàm `add_tx()`**

- Xóa khoảng trắng và chuyển mã giao dịch thành chữ in hoa
- Kiểm tra mã phải bắt đầu bằng VP và có ít nhất 4 chữ số phía sau
- Kiểm tra mã đã tồn tại trong sổ hay chưa
- Kiểm tra số tiền phải là số nguyên dương
- Chỉ thêm giao dịch khi tất cả dữ liệu hợp lệ

**Hàm `summary()`**

- Duyệt qua từng giao dịch trong sổ
- Đếm số giao dịch và cộng tổng số tiền
- Trả về số lượng giao dịch và tổng tiền

**Giải pháp 1 – `reconcile_v1()`**

- Dùng vòng lặp lồng nhau để tìm mã giao dịch tương ứng giữa hai sổ
- Nếu mã chỉ xuất hiện ở hệ thống thì đưa vào nhóm chỉ có ở hệ thống
- Nếu mã chỉ xuất hiện ở ngân hàng thì đưa vào nhóm chỉ có ở ngân hàng
- Nếu cùng mã nhưng khác số tiền thì đưa vào nhóm lệch tiền
- Sắp xếp kết quả theo mã tăng dần

**Giải pháp 2 – `reconcile_v2()`**

- Tạo bản sao của hai sổ để không làm thay đổi dữ liệu ban đầu
- Sắp xếp hai sổ theo mã giao dịch
- Sử dụng hai con trỏ để so sánh mã giao dịch
- Nếu mã bên nào nhỏ hơn thì đưa vào nhóm chỉ có ở bên đó
- Nếu hai mã giống nhau thì kiểm tra số tiền
- Thêm các giao dịch còn lại sau khi kết thúc vòng lặp

**Hàm `benchmark()`**

- Tạo dữ liệu thử nghiệm bằng `make_big_books()`
- Sử dụng `timeit` để đo thời gian chạy của hai giải pháp
- Chuyển thời gian từ giây sang mili giây
- Trả về kết quả để so sánh hiệu năng

## 4. So sánh độ phức tạp

Gọi n là số giao dịch trong sổ hệ thống và m là số giao dịch trong sổ ngân hàng

| Tiêu chí    | Giải pháp 1                | Giải pháp 2                        |
| ----------- | -------------------------- | ---------------------------------- |
| Cách làm    | Duyệt lồng nhau            | Sắp xếp và hai con trỏ             |
| Độ phức tạp | O(n × m)                   | O(n log n + m log m)               |
| Ưu điểm     | Dễ hiểu, dễ triển khai     | Nhanh hơn khi dữ liệu lớn          |
| Hạn chế     | Chậm khi số giao dịch tăng | Cần tạo bản sao và sắp xếp dữ liệu |
