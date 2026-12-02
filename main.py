"""Chương trình menu dòng lệnh đối soát VNPAY"""

from doi_soat import make_books, money, add_tx, summary
from doi_soat import reconcile_v1, reconcile_v2, benchmark


SIZES = (1000, 2000, 4000)


def show_menu():
    """In menu chính"""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def print_result(result):
    """In ba nhóm kết quả đối soát"""

    only_system, only_bank, different = result

    # Nhóm chỉ có ở hệ thống
    if only_system:
        print("Chỉ có ở hệ thống: " + ", ".join(only_system))
    else:
        print("Chỉ có ở hệ thống: (không có)")

    # Nhóm chỉ có ở ngân hàng
    if only_bank:
        print("Chỉ có ở ngân hàng: " + ", ".join(only_bank))
    else:
        print("Chỉ có ở ngân hàng: (không có)")

    # Nhóm lệch số tiền
    if different:
        items = []

        for code, system_amount, bank_amount in different:
            item = (
                f"{code} hệ thống {money(system_amount)}, "
                f"ngân hàng {money(bank_amount)}"
            )
            items.append(item)

        print("Lệch số tiền: " + "; ".join(items))
    else:
        print("Lệch số tiền: (không có)")


def add_menu(system, bank):
    """Menu phụ thêm giao dịch"""

    print("1. Sổ hệ thống  2. Sổ ngân hàng")
    choice = input("Chọn sổ: ").strip()

    if choice == "1":
        book = system
    elif choice == "2":
        book = bank
    else:
        print("Lựa chọn không hợp lệ.")
        return

    code_text = input("Nhập mã giao dịch: ")
    amount_text = input("Nhập số tiền: ")

    try:
        tx = add_tx(book, code_text, amount_text)
        print(
            f"Đã thêm {tx[0]} {money(tx[1])}. "
            f"Sổ có {len(book)} giao dịch."
        )
    except ValueError as error:
        print(f"Lỗi: {error}")


def reconcile_menu(system, bank):
    """Menu phụ chọn giải pháp đối soát"""

    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()

    if choice == "1":
        result = reconcile_v1(system, bank)
    elif choice == "2":
        result = reconcile_v2(system, bank)
    else:
        print("Lựa chọn không hợp lệ.")
        return

    print_result(result)


def benchmark_menu():
    """Đo và in thời gian chạy hai giải pháp"""

    rows = benchmark(SIZES)

    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")

    previous_v1 = None
    previous_v2 = None

    for n, ms_v1, ms_v2 in rows:
        text_v1 = f"{ms_v1:.1f}"
        text_v2 = f"{ms_v2:.1f}"

        # Tính tỉ lệ so với lần đo trước
        if previous_v1 is not None:
            ratio_v1 = ms_v1 / previous_v1
            ratio_v2 = ms_v2 / previous_v2

            text_v1 += f" (x{ratio_v1:.1f})"
            text_v2 += f" (x{ratio_v2:.1f})"

        print(f"{n} | {text_v1} | {text_v2}")

        previous_v1 = ms_v1
        previous_v2 = ms_v2


def main():
    """Vòng lặp menu chính"""

    system, bank = make_books()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            # Xem tóm tắt hai sổ
            system_count, system_total = summary(system)
            bank_count, bank_total = summary(bank)

            print(
                f"Hệ thống: {system_count} giao dịch, "
                f"tổng {money(system_total)}"
            )
            print(
                f"Ngân hàng: {bank_count} giao dịch, "
                f"tổng {money(bank_total)}"
            )

        elif choice == "2":
            add_menu(system, bank)

        elif choice == "3":
            reconcile_menu(system, bank)

        elif choice == "4":
            benchmark_menu()

        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()