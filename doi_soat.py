"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống VNPAY và ngân hàng

Mỗi giao dịch có dạng [mã giao dịch, số tiền]
"""

import timeit


SAMPLE_SYSTEM = [
    ["VP1001", 150000],
    ["VP1002", 2300000],
    ["VP1003", 89000],
    ["VP1005", 560000],
    ["VP1006", 1200000]
]

SAMPLE_BANK = [
    ["VP1006", 1200000],
    ["VP1001", 150000],
    ["VP1003", 98000],
    ["VP1004", 45000],
    ["VP1002", 2300000]
]


def make_books():
    """Có sẵn. Trả về bản sao hai sổ giao dịch"""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Tạo hai sổ giả lập"""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Định dạng số tiền"""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Kiểm tra và thêm giao dịch vào cuối sổ"""

    # Chuẩn hóa mã giao dịch
    code = code_text.strip().upper()

    # Kiểm tra mã bắt đầu bằng VP và có ít nhất 4 chữ số
    if len(code) < 6 or not code.startswith("VP") or not all("0" <= char <= "9" for char in code[2:]):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    # Kiểm tra mã đã tồn tại trong sổ chưa
    for tx in book:
        if tx[0] == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    # Kiểm tra số tiền
    try:
        amount = int(amount_text)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError("Số tiền phải là số nguyên dương")

    # Chỉ thêm khi tất cả dữ liệu hợp lệ
    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """Trả về số giao dịch và tổng tiền"""
    total = 0

    for tx in book:
        total += tx[1]

    return len(book), total


def reconcile_v1(system, bank):
    """Giải pháp 1: tìm kiếm bằng cách duyệt lồng nhau"""

    only_system = []
    only_bank = []
    different = []

    # Tìm giao dịch trong sổ hệ thống
    for system_tx in system:
        found = False

        for bank_tx in bank:
            if system_tx[0] == bank_tx[0]:
                found = True

                # Cùng mã nhưng khác số tiền
                if system_tx[1] != bank_tx[1]:
                    different.append((system_tx[0], system_tx[1], bank_tx[1]))

                break

        if not found:
            only_system.append(system_tx[0])

    # Tìm giao dịch chỉ có ở ngân hàng
    for bank_tx in bank:
        found = False

        for system_tx in system:
            if bank_tx[0] == system_tx[0]:
                found = True
                break

        if not found:
            only_bank.append(bank_tx[0])

    # Sắp xếp kết quả theo mã tăng dần
    only_system.sort()
    only_bank.sort()
    different.sort(key=lambda tx: tx[0])

    return only_system, only_bank, different


def reconcile_v2(system, bank):
    """Giải pháp 2: sắp xếp hai sổ và dùng hai con trỏ"""

    # Tạo bản sao để không làm thay đổi dữ liệu gốc
    system_copy = [tx[:] for tx in system]
    bank_copy = [tx[:] for tx in bank]

    # Sắp xếp hai bản sao theo mã giao dịch
    system_copy.sort(key=lambda tx: tx[0])
    bank_copy.sort(key=lambda tx: tx[0])

    only_system = []
    only_bank = []
    different = []

    i = 0
    j = 0

    # Duyệt đồng thời hai sổ
    while i < len(system_copy) and j < len(bank_copy):
        system_tx = system_copy[i]
        bank_tx = bank_copy[j]

        if system_tx[0] < bank_tx[0]:
            only_system.append(system_tx[0])
            i += 1

        elif system_tx[0] > bank_tx[0]:
            only_bank.append(bank_tx[0])
            j += 1

        else:
            # Hai mã giống nhau, kiểm tra số tiền
            if system_tx[1] != bank_tx[1]:
                different.append((system_tx[0], system_tx[1], bank_tx[1]))

            i += 1
            j += 1

    # Thêm các giao dịch còn lại của sổ hệ thống
    while i < len(system_copy):
        only_system.append(system_copy[i][0])
        i += 1

    # Thêm các giao dịch còn lại của sổ ngân hàng
    while j < len(bank_copy):
        only_bank.append(bank_copy[j][0])
        j += 1

    return only_system, only_bank, different


def benchmark(sizes, number=1):
    """Đo thời gian chạy của hai giải pháp bằng timeit"""

    results = []

    for n in sizes:
        # Tạo dữ liệu thử nghiệm
        system, bank = make_big_books(n)

        # Đo thời gian giải pháp 1
        time_v1 = timeit.timeit(
            lambda: reconcile_v1(system, bank),
            number=number
        )

        # Đo thời gian giải pháp 2
        time_v2 = timeit.timeit(
            lambda: reconcile_v2(system, bank),
            number=number
        )

        # Đổi giây sang mili giây
        ms_v1 = time_v1 * 1000 / number
        ms_v2 = time_v2 * 1000 / number

        results.append((n, ms_v1, ms_v2))

    return results