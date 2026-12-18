"""Лабораторна робота 1. Варіант 2: Перевірка контрольної цифри ISBN-13."""


def isbn13_valid(isbn: str) -> bool:
    """Перевірити контрольну цифру 13-значного ISBN. Дефіси й пробіли допускаються.

    Передумови:
        - isbn має бути рядком (str).
    Постумови:
        - Повертається True, якщо рядок містить лише цифри, дефіси або пробіли,
          має рівно 13 цифр і зважена сума за правилом ISBN-13 кратна 10.
        - Інакше повертається False.
    """
    if not isinstance(isbn, str):
        raise TypeError("Вхідний аргумент isbn має бути рядком (str).")

    digits: list[int] = []
    for ch in isbn:
        if "0" <= ch <= "9":
            digits.append(int(ch))
        elif ch in ("-", " "):
            continue
        else:
            return False

    if len(digits) != 13:
        return False

    total = 0
    for idx, digit in enumerate(digits):
        weight = 1 if idx % 2 == 0 else 3
        total += digit * weight

    return total % 10 == 0


def isbn13_valid_counted(isbn: str) -> tuple[bool, int]:
    """Варіант isbn13_valid з підрахунком кроків (перевірок символів та обчислень)."""
    steps = 1  # перевірка isinstance
    if not isinstance(isbn, str):
        raise TypeError("Вхідний аргумент isbn має бути рядком (str).")

    digits: list[int] = []
    for ch in isbn:
        steps += 1  # перевірка символу
        if "0" <= ch <= "9":
            digits.append(int(ch))
        elif ch in ("-", " "):
            continue
        else:
            return False, steps

    steps += 1  # перевірка len(digits) == 13
    if len(digits) != 13:
        return False, steps

    total = 0
    for idx, digit in enumerate(digits):
        steps += 1  # множення на вагу та додавання
        weight = 1 if idx % 2 == 0 else 3
        total += digit * weight

    steps += 1  # перевірка % 10 == 0
    return total % 10 == 0, steps


def _run_tests() -> None:
    # 1. Контрольний приклад з варіанта 2
    assert isbn13_valid("978-0-306-40615-7") is True
    # 2. Без дефісів і пробілів
    assert isbn13_valid("9780306406157") is True
    # 3. З пробілами замість дефісів
    assert isbn13_valid("978 0 306 40615 7") is True
    # 4. Помилкова контрольна цифра (7 -> 8)
    assert isbn13_valid("978-0-306-40615-8") is False
    # 5. Контрольна цифра дорівнює 0 (варіант кратності 10)
    assert isbn13_valid("978-3-16-148410-0") is True
    # 6. Інший префікс 979
    assert isbn13_valid("979-10-90636-07-1") is True
    # 7. Порожній рядок (граничний)
    assert isbn13_valid("") is False
    # 8. Лише дефіси та пробіли (граничний)
    assert isbn13_valid("---   ---") is False
    # 9. Коротший номер (12 цифр)
    assert isbn13_valid("978-0-306-40615") is False
    # 10. Довший номер (14 цифр)
    assert isbn13_valid("978-0-306-40615-70") is False
    # 11. Недопустимий символ (літера 'X' або '?')
    assert isbn13_valid("978-0-306-40615-X") is False
    assert isbn13_valid("978-0-306-40615-7!") is False

    # 12–15. Недопустимий тип входу
    for bad in (None, 9780306406157, ["9780306406157"], b"9780306406157"):
        try:
            isbn13_valid(bad)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError(f"Очікувався TypeError для {bad!r}")


if __name__ == "__main__":
    _run_tests()
    print("усі тести пройдено")

    sample_isbn = "978-0-306-40615-7"
    for count in (1, 100, 10_000):
        total_steps = 0
        for _ in range(count):
            ok, st = isbn13_valid_counted(sample_isbn)
            assert ok is True
            total_steps += st
        print(f"count={count}: total_steps={total_steps}")
