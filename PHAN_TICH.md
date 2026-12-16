# Phân tích và thiết kế: tra biển số ở cổng bãi xe

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `is_valid_plate` | `plate: str`, chuỗi đã chuẩn hóa | `True` nếu đúng `2 số + 1 chữ hoa + 4/5 số` | `False` với thiếu/thừa ký tự, O thay 0, hai chữ cái, ký tự thường hoặc ký tự ngoài ASCII |
| `add` | `raw: str`, `vehicle: str` | `"Đã ghi <plate> -> <vehicle>"` | Sai dạng: giữ raw trong thông báo; trùng: `"Biển số đã có: <plate> (<vehicle cũ>)"` |
| `find` | `raw: str` | Mã xe nếu biển hợp lệ và tồn tại | `None` nếu sai dạng hoặc chưa ghi |
| `find_similar` | `raw: str` | Danh sách biển ghi trúng, tối đa vài phần tử, theo vị trí trái sang phải | `[]` nếu sai độ dài, sai/chỉ sai hai ký tự, không nằm cặp `LOOK_ALIKE` |
| `gate_message` | `raw: str` | `"Mở cổng..."`, hoặc `"Kiểm tra lại..."`, hoặc `"Không có xe..."` | Chuỗi cổng tương ứng; chuỗi trống là không có xe |

## 2. Chạy tay find_similar("30A-123.4S")

| Vị trí | Ký tự | Ký tự thay | Biển sinh ra | Có trong sổ? |
|---|---|---|---|---|
| 0 | `3` | không có | không sinh | không tra |
| 1 | `0` | `D` | `3DA1234S` | không |
| 2 | `A` | không có | không sinh | không tra |
| 7 | `S` | `5` | `30A12345` | có |

## 3. Thiết kế find_similar, số biển sinh ra
Chuỗi đọc được chuẩn hóa rồi duyệt từng ký tự có mặt trong `LOOK_ALIKE`, thay đúng một ký tự bằng ký tự đối tác, rồi tra dict. Với biển 8 ký tự, mỗi vị trí tối đa 1 thay thế, nên tối đa 8 biển sinh ra; với biển 7 ký tự tối đa 7. Chi phí O(L) thời gian và O(k) bộ nhớ tạm với `L <= 8`, `k <= 8`. Không cần duyệt 100.000 xe đã ghi.

## 4. So với cách duyệt mọi biển
Với 100.000 xe đã ghi và 50.000 lần tra gần đúng, duyệt toàn bộ sổ cho khoảng 100.000 x 50.000 = 5.000.000.000 phép so sánh biển. Cách sinh thay thế chỉ tra tối đa 8 ô dict cho mỗi lần, khoảng 400.000 lần tra, cộng kiểm tra chuỗi. Với 50.000 tra cổng chính xác, mỗi tra là O(1) trung bình.

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `30a12345` | Mở cổng `30A12345 (XE1001)` | Đạt test |
| `3OA-111.11` | Không hợp lệ | Đạt test |
| `30A-123.47` | Không gần đúng (7 và 5 không thuộc cặp) | Không gợi ý |
| `51F-BB8.12` | Sai hai vị trí | `[]` |
| `51F-8B8.12` | Gợi ý `51F88812` | `["51F88812"]` |
| `290-555.10` | Gợi ý `29D55510 (XE1005)` | Gợi ý đúng |

## 6. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize_plate` | O(L), `L <= 8` thực tế | O(L) |
| `is_valid_plate` | O(L) | O(1) |
| `add` | O(L) | O(1) trung bình, mỗi lần ghi tăng dict O(1) |
| `find` | O(L) trung bình | O(1) |
| `find_similar` | O(L) tra dict | O(L) danh sách |
| `gate_message` | O(L) trung bình | O(L) |
| Toàn bộ ghi 100.000 | O(nL), trung bình O(n) theo n | O(n) |

## Nghiên cứu mở rộng

Nội dung tìm hiểu (bằng lời của bạn): open addressing lưu khóa trực tiếp trong mảng. Khi va chạm, dò tuyến tính kiểm tra ô kế tiếp vòng lại đầu mảng đến khi có ô trống. Khi tra, bắt đầu đúng hash rồi dò cho tới khi gặp khóa hoặc ô trống. Không dùng danh sách như chaining.

| Thử | Kết quả | Ghi chú |
|---|---|---|
| Hệ số tải 0,5 | Open 2385.1721; chaining 1.2500 | Đo bằng script trên máy này |
| Hệ số tải 0,75 | Open 3632.6761; chaining 1.3750 | Đo bằng script trên máy này |
| Hệ số tải 0,9 | Open 4383.1177; chaining 1.4500 | Đo bằng script trên máy này |
| Hệ số tải 0,99 | Open 4830.1587; chaining 1.4950 | Đo bằng script trên máy này |

Phiên bản Python và máy đo: Python 3.14.5, bảng 10.007 ô, ASUS TUF Gaming F15, Intel Core i5-12500H. Chaining là công thức `1 + alpha/2` phù hợp tra thành công; open addressing được chạy tự động bằng `nghien_cuu.py`.

Kết luận gửi nhóm: open addressing phải giữ hệ số tải thấp hơn chaining vì mọi khóa trùng chỗ tham gia cùng cụm dò tuyến tính; cụm càng dài, mỗi tra mới vừa phải vượt cụm cũ. Chaining chỉ tạo bucket dài khi hệ số tải cao, mà tra trung bình vẫn khoảng `1 + alpha/2`. Theo đo, hiện tượng tệ bắt đầu rõ từ 0.75 trở lên; thực tế thường giữ dưới 0.7 và 0.9 gần như không an toàn.

Nguồn đã đọc:

1. CLRS, *Introduction to Algorithms*, Open addressing / Hash tables.
2. Python documentation, random/hash table data structures: https://docs.python.org/3/tutorial/datastructures.html
