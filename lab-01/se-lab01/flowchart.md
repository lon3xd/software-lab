# Блок-схема (ISO 5807, Mermaid)

```mermaid
flowchart TD
    S([Початок isbn13_valid]) --> IN[/Вхід: isbn/]
    IN --> C1{isinstance isbn, str ?}
    C1 -- Ні --> ERR([Викинути TypeError])
    C1 -- Так --> L1{Є наступний символ ch у isbn ?}
    L1 -- Так --> C2{ch цифра 0..9 ?}
    C2 -- Так --> ADD[Додати int ch до digits] --> L1
    C2 -- Ні --> C3{ch є '-' або ' ' ?}
    C3 -- Так --> L1
    C3 -- Ні --> RETF1[/Вивести: False/] --> E([Кінець])
    L1 -- Ні --> C4{len digits == 13 ?}
    C4 -- Ні --> RETF2[/Вивести: False/] --> E
    C4 -- Так --> L2{Для idx, digit у digits}
    L2 -- Так --> C5{idx парний ?}
    C5 -- Так --> W1[weight = 1] --> SUM[total += digit * weight] --> L2
    C5 -- Ні --> W3[weight = 3] --> SUM
    L2 -- Ні --> RET[/Вивести: total % 10 == 0/] --> E
```

| Ромб | Умова в коді (рядок `algo.py`) |
|---|---|
| `isinstance isbn, str ?` | `if not isinstance(isbn, str):` (рядок 15) |
| `Є наступний символ ch у isbn ?` | `for ch in isbn:` (рядок 19) |
| `ch цифра 0..9 ?` | `if "0" <= ch <= "9":` (рядок 20) |
| `ch є '-' або ' ' ?` | `elif ch in ("-", " "):` (рядок 22) |
| `len digits == 13 ?` | `if len(digits) != 13:` (рядок 27) |
| `Для idx, digit у digits` | `for idx, digit in enumerate(digits):` (рядок 31) |
| `idx парний ?` | `weight = 1 if idx % 2 == 0 else 3` (рядок 32) |
