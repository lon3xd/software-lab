"""Виконувана приймальна модель для варіанта 2: Прокат камер."""
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass(frozen=True)
class CameraRental:
    id: str
    student_id: str
    start: int     # хвилини [0, 360)
    end: int       # хвилини (0, 360]
    cameras: int   # 1..capacity


@dataclass
class CameraDesk:
    capacity: int = 2
    max_time: int = 360
    max_extension: int | None = None
    rentals: dict[str, CameraRental] = field(default_factory=dict)
    audit_log: list[str] = field(default_factory=list)

    def _peak_load(self, items: list[CameraRental]) -> int:
        changes: dict[int, int] = defaultdict(int)
        for r in items:
            changes[r.start] += r.cameras
            changes[r.end] -= r.cameras
        occupied = 0
        peak = 0
        for t in sorted(changes):
            occupied += changes[t]
            if occupied > peak:
                peak = occupied
        return peak

    def decide(self, req: CameraRental) -> str:
        if not isinstance(req.id, str) or not req.id.strip():
            return "invalid-id"
        if not isinstance(req.student_id, str) or not req.student_id.strip():
            return "invalid-student-id"
        if (
            isinstance(req.start, bool)
            or isinstance(req.end, bool)
            or not isinstance(req.start, int)
            or not isinstance(req.end, int)
            or not (0 <= req.start < req.end <= self.max_time)
        ):
            return "invalid-time"
        if isinstance(req.cameras, bool) or not isinstance(req.cameras, int) or not (1 <= req.cameras <= self.capacity):
            return "invalid-cameras"
        if req.id in self.rentals:
            return "duplicate-retry" if self.rentals[req.id] == req else "id-conflict"
        if self._peak_load([*self.rentals.values(), req]) > self.capacity:
            return "cameras-busy"
        return "accepted"

    def submit(self, req: CameraRental) -> str:
        decision = self.decide(req)
        if decision == "accepted":
            self.rentals[req.id] = req
        self.audit_log.append(f"{req.id}:{req.student_id}:[{req.start},{req.end})x{req.cameras}->{decision}")
        return decision

    def extend(self, rental_id: str, extra_minutes: int, operator_confirmed: bool = False) -> str:
        if rental_id not in self.rentals:
            decision = "not-found"
        elif not operator_confirmed:
            decision = "operator-required"
        elif isinstance(extra_minutes, bool) or not isinstance(extra_minutes, int) or extra_minutes <= 0:
            decision = "invalid-extension"
        elif self.max_extension is not None and extra_minutes > self.max_extension:
            decision = "extension-limit-exceeded"
        else:
            cur = self.rentals[rental_id]
            new_end = cur.end + extra_minutes
            if new_end > self.max_time:
                decision = "invalid-time"
            else:
                updated = CameraRental(cur.id, cur.student_id, cur.start, new_end, cur.cameras)
                others = [r for k, r in self.rentals.items() if k != rental_id]
                if self._peak_load([*others, updated]) > self.capacity:
                    decision = "cameras-busy"
                else:
                    self.rentals[rental_id] = updated
                    decision = "accepted"
        self.audit_log.append(f"EXTEND:{rental_id}:+{extra_minutes}->{decision}")
        return decision


def scenarios():
    # Контрольний сценарій: дві камери; [0,360); студентський ID; одна камера [40,80)
    desk = CameraDesk(capacity=2, max_time=360, max_extension=None)
    yield "T01", "R1", desk.submit(CameraRental("B0", "", 0, 20, 1)), "invalid-student-id"
    yield "T02", "R1", desk.submit(CameraRental("B1", "ST-101", 40, 400, 1)), "invalid-time"
    yield "T03", "R1", desk.submit(CameraRental("B2", "ST-101", 0, 30, 3)), "invalid-cameras"

    r_base = CameraRental("C1", "ST-001", 40, 80, 1)
    yield "T04", "R2", desk.submit(r_base), "accepted"
    # Запит 2 камер [50,60) має відмову (1 + 2 = 3 > 2)
    yield "T05", "R2", desk.submit(CameraRental("C2", "ST-002", 50, 60, 2)), "cameras-busy"
    # Запит 2 камер [80,100) допустимий (піввідкритий інтервал, не перетинає [40,80))
    yield "T06", "R2", desk.submit(CameraRental("C3", "ST-003", 80, 100, 2)), "accepted"

    # Повтор і конфлікт ID + незмінність журналу
    yield "T07", "R3", desk.submit(r_base), "duplicate-retry"
    yield "T08", "R3", desk.submit(CameraRental("C1", "ST-001", 40, 80, 2)), "id-conflict"
    yield "T09", "R3", len(desk.rentals), 2

    # Продовження без підтвердження оператора заборонене
    yield "T10", "R4", desk.extend("C3", 15, operator_confirmed=False), "operator-required"

    # Обов'язковий експеримент: до обмеження (+30 хв дозволено, якщо камери вільні) vs обмеження до 20 хв
    exp_before = CameraDesk(capacity=2, max_time=360, max_extension=None)
    assert exp_before.submit(CameraRental("E1", "ST-010", 40, 80, 1)) == "accepted"
    yield "T11", "R4", exp_before.extend("E1", 30, operator_confirmed=True), "accepted"

    exp_after = CameraDesk(capacity=2, max_time=360, max_extension=20)
    assert exp_after.submit(CameraRental("E1", "ST-010", 40, 80, 1)) == "accepted"
    yield "T12", "R4", exp_after.extend("E1", 30, operator_confirmed=True), "extension-limit-exceeded"
    yield "T13", "R4", exp_after.extend("E1", 20, operator_confirmed=True), "accepted"
    yield "T14", "R5", len(desk.audit_log) == 9, True


def trace(requirements: set[str], tests: list[tuple[str, str, object, object]]) -> dict[str, list[str]]:
    edges: dict[str, set[str]] = defaultdict(set)
    for test_id, targets, *_ in tests:
        for key in targets.split(","):
            if key not in requirements:
                raise ValueError(f"{test_id}: невідома вимога {key}")
            edges[key].add(test_id)
    return {r: sorted(edges[r]) for r in sorted(requirements)}


if __name__ == "__main__":
    cases = list(scenarios())
    for test_id, req, got, expected in cases:
        print(f"{test_id} | {req} | {got} | {expected}")
        assert got == expected, f"{test_id}: очікувалось {expected!r}, отримано {got!r}"
    coverage = trace({"R1", "R2", "R3", "R4", "R5"}, cases)
    assert all(coverage.values()), "Не всі вимоги покрито тестами"
    print("Trace:", coverage)
    print("усі приймальні перевірки пройдено")
