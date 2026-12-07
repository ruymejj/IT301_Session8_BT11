"""Chỉnh sửa thứ tự danh sách phát: danh sách liên kết đơn, mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class EditablePlaylist:
    def __init__(self):
        self.head = None    # bài đầu danh sách phát
        self.tail = None    # bài cuối danh sách phát
        self.size = 0       # số bài
        self._codes = set() # tập mã bài đã có, để kiểm tra trùng trong O(1)

    # ----------------------------------------------------------------- phụ trợ

    @staticmethod
    def _normalize_code(code):
        """Xóa khoảng trắng hai đầu và chuyển mã bài thành chữ hoa."""
        return code.strip().upper()

    @staticmethod
    def _code_of(node):
        """Lấy mã bài từ chuỗi "MÃ_BÀI - TÊN_BÀI" của một node."""
        return node.value.split(" - ", 1)[0]

    def _find(self, code):
        """Trả về node có mã code (đã chuẩn hóa), hoặc None nếu không có."""
        current = self.head
        while current is not None:
            if self._code_of(current) == code:
                return current
            current = current.next
        return None

    # ------------------------------------------------------------- chức năng

    def add_song(self, code, title):
        """Thêm một bài vào cuối danh sách phát. Trả về thông báo (xem đề, mục 2.1)."""
        code = self._normalize_code(code)
        title = title.strip()
        if code in self._codes:
            return f"Bài {code} đã có trong danh sách phát."

        new_node = Node(f"{code} - {title}")
        if self.head is None:
            # Danh sách trống: node mới vừa là đầu vừa là cuối
            self.head = new_node
            self.tail = new_node
        else:
            # Nối node mới vào sau tail rồi dời tail sang node mới
            self.tail.next = new_node
            self.tail = new_node
        self._codes.add(code)
        self.size += 1
        return f"Đã thêm: {new_node.value}"

    def insert_after(self, after_code, code, title):
        """Chèn một bài mới ngay sau bài có mã after_code. Trả về thông báo (xem đề, mục 2.2)."""
        after_code = self._normalize_code(after_code)
        code = self._normalize_code(code)
        title = title.strip()

        # Bẫy 1: kiểm tra trùng TRƯỚC khi tìm bài mốc
        if code in self._codes:
            return f"Bài {code} đã có trong danh sách phát."

        # Bẫy 2: không có bài mốc (kể cả danh sách trống)
        anchor = self._find(after_code)
        if anchor is None:
            return f"Không tìm thấy bài {after_code} để chèn sau."

        new_node = Node(f"{code} - {title}")
        # Bước 1: node mới trỏ tới phần sau của bài mốc (giữ lại phần đuôi)
        new_node.next = anchor.next
        # Bước 2: bài mốc trỏ tới node mới (chỉ làm sau bước 1)
        anchor.next = new_node
        # Bẫy 3: chèn sau bài cuối thì node mới trở thành tail
        if anchor is self.tail:
            self.tail = new_node
        self._codes.add(code)
        self.size += 1
        return f"Đã chèn: {new_node.value} (sau {after_code})"

    def move_to_top(self, code):
        """Đưa bài có mã code lên đầu danh sách phát. Trả về thông báo (xem đề, mục 2.3)."""
        code = self._normalize_code(code)

        # Bẫy 5: danh sách trống
        if self.head is None:
            return f"Không tìm thấy bài {code} trong danh sách phát."
        # Bẫy 5: bài đã ở đầu (kể cả khi chỉ có một bài)
        if self._code_of(self.head) == code:
            return f"Bài {code} đã ở đầu danh sách phát."

        # Duyệt và giữ node đứng trước (prev) để có thể gỡ node hiện tại
        prev = self.head
        current = self.head.next
        while current is not None and self._code_of(current) != code:
            prev = current
            current = current.next

        if current is None:
            return f"Không tìm thấy bài {code} trong danh sách phát."

        # Gỡ current: prev nhảy qua current, nối thẳng tới node sau current
        prev.next = current.next
        # Bẫy 4: nếu gỡ node cuối thì tail lùi về prev (prev.next lúc này là None)
        if current is self.tail:
            self.tail = prev
        # Nối chính node current vào đầu danh sách
        current.next = self.head
        self.head = current
        # size không đổi: chỉ di chuyển node, không thêm/bớt
        return f"Đã đưa lên đầu: {current.value}"

    def to_lines(self):
        """Trả về list các dòng hiển thị danh sách phát (xem đề, mục 2.4)."""
        if self.head is None:
            return ["Danh sách phát đang trống."]
        lines = []
        current = self.head
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.next
            index += 1
        return lines


if __name__ == "__main__":
    playlist = EditablePlaylist()
    print(playlist.add_song("ZM001", "Bình minh trên phố"))
    print(playlist.add_song("  zm002 ", " Mưa đêm "))
    print(playlist.add_song("ZM003", "Đường về nhà"))
    print(playlist.insert_after("zm001", "ZM004", "Phố cũ"))
    print(playlist.insert_after("ZM999", "ZM005", "Gió qua thềm"))
    print(playlist.insert_after("ZM002", "zm004", "Phố cũ"))
    print(playlist.insert_after("ZM003", "ZM005", "Gió qua thềm"))
    print(playlist.add_song("ZM006", "Ngày nắng"))
    for line in playlist.to_lines():
        print(line)
    print(playlist.move_to_top("ZM001"))
    print(playlist.move_to_top("ZM999"))
    print(playlist.move_to_top("zm006"))
    print(playlist.add_song("ZM007", "Đêm thành phố"))
    for line in playlist.to_lines():
        print(line)
    print("Số bài:", playlist.size, "| bài cuối:", playlist.tail.value)
