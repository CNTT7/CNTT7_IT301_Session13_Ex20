"""Tra xe theo biển số đọc từ camera cổng bãi xe Xanh SM, kể cả khi camera đọc nhầm một ký tự."""

LOOK_ALIKE = {"0": "D", "D": "0", "8": "B", "B": "8", "1": "I", "I": "1", "5": "S", "S": "5", "2": "Z", "Z": "2"}


def normalize_plate(raw):
    """Có sẵn. Bỏ dấu gạch, dấu chấm, khoảng trắng; chữ in hoa. Ví dụ "30A-123.45" thành "30A12345"."""
    return raw.replace("-", "").replace(".", "").replace(" ", "").upper()


def is_valid_plate(plate):
    """Biển (đã chuẩn hóa) hợp lệ: 2 chữ số, 1 chữ cái, rồi 4 hoặc 5 chữ số."""
    if len(plate) not in (7, 8):
        return False
    province = plate[0:2]
    if not (province[0] in "0123456789" and province[1] in "0123456789"):
        return False
    if plate[2] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        return False
    return all(character in "0123456789" for character in plate[3:])


class PlateIndex:
    def __init__(self):
        self.vehicles = {}

    def add(self, raw, vehicle):
        """Ghi biển số của một xe; trả dòng thông báo."""
        plate = normalize_plate(raw)
        if not is_valid_plate(plate):
            return "Biển số không hợp lệ: %s" % raw
        if plate in self.vehicles:
            return "Biển số đã có: %s (%s)" % (plate, self.vehicles[plate])
        self.vehicles[plate] = vehicle
        return "Đã ghi %s -> %s" % (plate, vehicle)

    def find(self, raw):
        """Mã xe của biển số đọc được, không có thì None."""
        plate = normalize_plate(raw)
        if not is_valid_plate(plate):
            return None
        return self.vehicles.get(plate)

    def find_similar(self, raw):
        """Các biển đã ghi khác biển đọc được đúng một ký tự theo bảng LOOK_ALIKE, theo thứ tự vị trí ký tự."""
        plate = normalize_plate(raw)
        if len(plate) not in (7, 8):
            return []
        found = []
        # Sinh thay thế tại từng vị trí; tra trực tiếp trong dict thay vì duyệt sổ.
        # Thời gian O(L), L <= 8 cho mỗi lần tra.
        for position, character in enumerate(plate):
            replacement = LOOK_ALIKE.get(character)
            if replacement is None:
                continue
            candidate = plate[:position] + replacement + plate[position + 1:]
            if candidate != plate and candidate in self.vehicles:
                if candidate not in found:
                    found.append(candidate)
        return found

    def gate_message(self, raw):
        """Dòng hiển thị ở cổng bãi xe."""
        plate = normalize_plate(raw)
        vehicle = self.find(raw)
        if vehicle is not None:
            return "Mở cổng: %s (%s)" % (plate, vehicle)
        similar = self.find_similar(raw)
        if similar:
            suggestions = []
            for candidate in similar:
                suggestions.append("%s (%s)" % (candidate, self.vehicles[candidate]))
            return "Kiểm tra lại: %s có thể là %s" % (
                plate,
                ", ".join(suggestions),
            )
        return "Không có xe: %s" % plate


if __name__ == "__main__":
    index = PlateIndex()
    for raw, vehicle in [("30A-123.45", "XE1001"), ("51F-888.12", "XE1002"), ("30A 12346", "XE1003"),
                         ("30a12345", "XE1009"), ("3OA-111.11", "XE1004"), ("29D-555.10", "XE1005")]:
        print(index.add(raw, vehicle))
    for raw in ("30A12345", "51F-BB8.12", "30A-I23.45", "290-555.10", "30A-123.4S", "30A-123.47"):
        print(index.gate_message(raw))
