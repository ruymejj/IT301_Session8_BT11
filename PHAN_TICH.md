# Phân tích và thiết kế: sắp xếp lại danh sách phát

Cấu trúc dữ liệu: danh sách liên kết đơn, có `head`, `tail`, `size`. Mỗi `Node` giữ `value` là chuỗi `"MÃ_BÀI - TÊN_BÀI"` và `next`.
Mọi mã bài nhận vào được chuẩn hóa bằng `strip().upper()`, tên bài bằng `strip()`.
Ngoài ra lớp giữ thêm `_codes` (một `set` các mã bài đã có) để kiểm tra trùng trong O(1). `_codes` chỉ chứa mã bài, không lưu danh sách phát: thứ tự bài vẫn nằm hoàn toàn trong các node.

Bất biến phải giữ sau mọi chức năng:

- `size` bằng đúng số node đi được từ `head`;
- `tail` là node cuối và `tail.next is None`;
- danh sách trống thì `head is None` và `tail is None`.

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_song(code, title)` | `code: str`, `title: str` | `str`: `"Đã thêm: ZM001 - Bình minh trên phố"` | Trùng mã: `"Bài ZM001 đã có trong danh sách phát."` (danh sách giữ nguyên). Nhờ `tail` được giữ đúng ở bẫy 3 và 4, bài mới luôn nối đúng vào cuối. |
| `insert_after(after_code, code, title)` | `after_code: str`, `code: str`, `title: str` | `str`: `"Đã chèn: ZM004 - Phố cũ (sau ZM001)"` | **Bẫy 1**, trùng mã (kiểm tra trước, kể cả khi không có bài mốc): `"Bài ZM003 đã có trong danh sách phát."`<br>**Bẫy 2**, không có bài mốc hoặc danh sách trống: `"Không tìm thấy bài ZM999 để chèn sau."`<br>**Bẫy 3**, chèn sau bài cuối: vẫn trả về `"Đã chèn: ... (sau ZM003)"`, đồng thời `tail` dời sang node mới. |
| `move_to_top(code)` | `code: str` | `str`: `"Đã đưa lên đầu: ZM002 - Mưa đêm"` (`size` không đổi) | **Bẫy 4**, bài ở cuối: vẫn trả về `"Đã đưa lên đầu: ..."`, đồng thời `tail` lùi về node đứng trước.<br>**Bẫy 5**, bài đã ở đầu (kể cả danh sách một bài): `"Bài ZM001 đã ở đầu danh sách phát."`<br>**Bẫy 5**, không có bài hoặc danh sách trống: `"Không tìm thấy bài ZM999 trong danh sách phát."` |
| `to_lines()` | không có | `list[str]`: `["1. ZM001 - Bình minh trên phố", "2. ZM004 - Phố cũ", ...]` | Danh sách trống: `["Danh sách phát đang trống."]` |

## 2. Giải pháp

### insert_after: thứ tự gán hai liên kết, hình vẽ khi gán ngược thứ tự

Gọi bài mốc là `anchor` và node mới là `new_node`. Hai liên kết phải gán:

1. **Gán trước:** `new_node.next = anchor.next`. Node mới "nắm" lấy phần đuôi phía sau bài mốc.
2. **Gán sau:** `anchor.next = new_node`. Bài mốc chuyển sang trỏ vào node mới.
3. Nếu `anchor is tail` thì `tail = new_node` (bẫy 3). Cuối cùng `size += 1`.

**Đúng thứ tự** (chèn ZM004 sau ZM001):

```
Ban đầu:
  ZM001 ──> ZM002 ──> ZM003 ──> None
  anchor
                    new_node: [ZM004] ──> None

Bước 1: new_node.next = anchor.next
  ZM001 ──> ZM002 ──> ZM003 ──> None
             ^
  [ZM004] ───┘

Bước 2: anchor.next = new_node
  ZM001 ──> ZM004 ──> ZM002 ──> ZM003 ──> None      ✔ không mất node nào
```

**Gán ngược thứ tự** (gán `anchor.next = new_node` trước):

```
Bước 1 (sai): anchor.next = new_node
  ZM001 ──> [ZM004] ──> None
            ZM002 ──> ZM003 ──> None     <- không còn ai trỏ tới ZM002: phần đuôi bị "rơi" mất

Bước 2 (sai): new_node.next = anchor.next   (anchor.next lúc này chính là new_node!)
  ZM001 ──> [ZM004] ──┐
              ^       │
              └───────┘                  <- ZM004 tự trỏ vào chính nó: vòng lặp vô hạn
```

Kết quả: mất ZM002 và ZM003, `to_lines()` sẽ lặp mãi, `size` và `tail` sai.

### move_to_top: node cần giữ khi duyệt, hình vẽ hai trường hợp (bài ở giữa, bài ở cuối)

Trong danh sách liên kết đơn, một node không biết node đứng trước nó. Muốn gỡ `current` ra thì phải sửa `prev.next`, vì vậy khi duyệt phải **giữ cả `prev` (node đứng ngay trước) lẫn `current`**. Trường hợp bài ở đầu đã được xử lý riêng (bẫy 5), nên khi duyệt `prev` luôn tồn tại.

**Trường hợp 1: bài ở giữa** (đưa ZM002 lên đầu, danh sách ZM001, ZM002, ZM003):

```
Ban đầu:
  head                         tail
  ZM001 ──> ZM002 ──> ZM003 ──> None
  prev      current

(1) prev.next = current.next          # gỡ ZM002: ZM001 nhảy qua ZM002
  ZM001 ──> ZM003 ──> None
            ^
  ZM002 ────┘   (current vẫn còn trỏ tới ZM003, nhưng không ai trỏ tới nó)

(2) current.next = head               # ZM002 trỏ vào đầu cũ
  ZM002 ──> ZM001 ──> ZM003 ──> None

(3) head = current
  head                          tail
  ZM002 ──> ZM001 ──> ZM003 ──> None      ✔ tail không đổi
```

Liên kết phải sửa: `prev.next` (ZM001), `current.next` (ZM002), `head`.

**Trường hợp 2: bài ở cuối** (đưa ZM003 lên đầu, bẫy 4):

```
Ban đầu:
  head                tail
  ZM001 ──> ZM002 ──> ZM003 ──> None
            prev      current

(1) prev.next = current.next          # current.next là None, nên ZM002 thành node cuối
  ZM001 ──> ZM002 ──> None

(2) current is tail  ->  tail = prev  # BẮT BUỘC: tail lùi về ZM002
(3) current.next = head
(4) head = current
  head                tail
  ZM003 ──> ZM001 ──> ZM002 ──> None      ✔ tail.next là None
```

Liên kết phải sửa: `prev.next` (thành None), `tail` (lùi về `prev`), `current.next`, `head`.

Nếu quên bước (2), `tail` vẫn trỏ vào ZM003, lúc này đang đứng đầu. Lần `add_song("ZM004")` sau đó sẽ gán `ZM003.next = ZM004`, làm ZM001 và ZM002 bị cắt mất: `ZM003 -> ZM004 -> None`.

## 3. Mã giả

### insert_after

```
insert_after(after_code, code, title):
    after_code <- chuẩn hóa(after_code);  code <- chuẩn hóa(code);  title <- strip(title)
    nếu code thuộc _codes:                           # bẫy 1, kiểm tra trước
        trả về "Bài {code} đã có trong danh sách phát."
    anchor <- tìm(after_code)
    nếu anchor = None:                               # bẫy 2 (cả khi danh sách trống)
        trả về "Không tìm thấy bài {after_code} để chèn sau."
    new_node <- Node("{code} - {title}")
    new_node.next <- anchor.next                     # (1) giữ phần đuôi trước
    anchor.next   <- new_node                        # (2) rồi mới nối mốc vào node mới
    nếu anchor là tail: tail <- new_node             # bẫy 3
    thêm code vào _codes;  size <- size + 1
    trả về "Đã chèn: {new_node.value} (sau {after_code})"
```

### move_to_top

```
move_to_top(code):
    code <- chuẩn hóa(code)
    nếu head = None:                                 # bẫy 5, danh sách trống
        trả về "Không tìm thấy bài {code} trong danh sách phát."
    nếu mã(head) = code:                             # bẫy 5, đã ở đầu
        trả về "Bài {code} đã ở đầu danh sách phát."
    prev <- head;  current <- head.next
    trong khi current khác None và mã(current) khác code:
        prev <- current;  current <- current.next
    nếu current = None:                              # bẫy 5, không có bài
        trả về "Không tìm thấy bài {code} trong danh sách phát."
    prev.next <- current.next                        # gỡ current
    nếu current là tail: tail <- prev                # bẫy 4
    current.next <- head                             # nối current vào đầu
    head <- current
    # size giữ nguyên
    trả về "Đã đưa lên đầu: {current.value}"
```

## 4. Big-O thời gian (n là số bài)

| Chức năng | Big-O | Lý do |
|---|---|---|
| `add_song` | O(1) | Kiểm tra trùng bằng `set` `_codes` tốn O(1) trung bình. Nối vào sau `tail` rồi dời `tail` tốn O(1), không cần duyệt. (Nếu kiểm tra trùng bằng cách duyệt danh sách thì sẽ thành O(n).) |
| `insert_after` | O(n) | Kiểm tra trùng tốn O(1) nhờ `_codes`. Tìm bài mốc phải duyệt, tốn O(n). Phần gán 2 liên kết và cập nhật `tail`, `size` là O(1). |
| `move_to_top` | O(n) | Duyệt tìm `prev` và `current` tốn O(n). Gỡ và nối vào đầu tốn O(1). |
| `to_lines` | O(n) | Duyệt qua mỗi node một lần để tạo dòng. |

Trong `move_to_top`: phần tìm tốn **O(n)** (trường hợp xấu nhất là bài ở cuối hoặc không có), phần gỡ và nối tốn **O(1)** (chỉ sửa `prev.next`, `current.next`, `head`, có thể thêm `tail`, không dời phần tử nào).

So với list Python:

- **Tìm kiếm** như nhau, đều O(n), vì phải so mã từng bài.
- **Chèn hoặc gỡ** thì khác nhau:
  - Với `list`, `insert(i, x)`, `pop(i)` hay `insert(0, x)` phải **dời toàn bộ phần tử phía sau** vị trí đó, tốn O(n). Đưa một bài lên đầu cần `pop(i)` rồi `insert(0, ...)`, nghĩa là dời hai lần.
  - Với danh sách liên kết, khi đã đứng ở đúng node thì chèn hoặc gỡ chỉ là sửa vài con trỏ, tốn **O(1)**, không dời gì.
- **Truy cập theo chỉ số**: `list` làm được trong O(1), còn danh sách liên kết phải duyệt, tốn O(n).
- Cái giá phải trả là người viết tự giữ `head`, `tail`, `size` luôn đúng và sửa liên kết đúng thứ tự (bẫy 3, bẫy 4, thứ tự gán ở `insert_after`).
