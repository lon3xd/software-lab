"""Лабораторна 3. План проєкту. Варіант 2: Облік лабораторного обладнання."""
import csv
import random

# ---- параметри (змінюються на захисті) ----
DEADLINE_DAYS = 50        # 10 тижнів * 5 робочих днів
TEAM = 4                  # PM (частково) + 2 розробники + 1 тестувальник
RATE = 400                # гривень за годину
BUDGET_LIMIT = 380_000    # ліміт бюджету, грн
RESERVE_PCT = 0.20        # 20% резерв
RUNS = 10_000
SEED = 2026

rows = list(csv.DictReader(open("estimates.csv", encoding="utf-8")))
risks = [   # (назва, ймовірність, збиток у днях): перенесено з risks.md
    ("Дублікати та нестандартні формати в наявній електронній таблиці", 0.45, 4.0),
    ("Несумісність шаблону QR-наліпок із термопринтером кафедри", 0.30, 2.5),
    ("Затримка погодження форми акту інвентаризації", 0.35, 3.0),
    ("Хвороба чи зниження доступності одного розробника", 0.20, 4.0),
    ("Блокування SMTP/Telegram-бота при масових нагадуваннях", 0.25, 2.0),
    ("Втрата зв'язку приладів без інвентарних номерів при імпорті", 0.30, 3.0),
]

# R1. Правило 100 %
leaves = [r for r in rows if r["O"] != ""]
groups = [r for r in rows if r["O"] == "" and r["code"] != "0"]
group_hours = {g["code"]: 0 for g in groups}
for leaf in leaves:
    assert leaf["parent"] in group_hours
    group_hours[leaf["parent"]] += int(leaf["hours"])

total_hours = sum(group_hours.values())
print("=== R1. ПРАВИЛО 100 % WBS ===")
print(f"Листових пакетів: {len(leaves)}, груп 2-го рівня: {len(groups)}, усього годин: {total_hours}")
for g in groups:
    gh = group_hours[g["code"]]
    print(f"  {g['code']} {g['name']}: {gh} год ({gh / total_hours * 100:.1f}%)")

# R2. PERT + звірка з Desharnais
print("\n=== R2. PERT-ОЦІНКИ ТА ПЕРЕВІРКА МОДЕЛЛЮ ===")
pert = {}
for leaf in leaves:
    o, m, p = float(leaf["O"]), float(leaf["M"]), float(leaf["P"])
    e = (o + 4 * m + p) / 6.0
    sd = (p - o) / 6.0
    preds = [x.strip() for x in leaf["predecessors"].split(";") if x.strip()]
    pert[leaf["code"]] = dict(
        name=leaf["name"], o=o, m=m, p=p, e=e, sd=sd,
        hours=int(leaf["hours"]), role=leaf["role"], preds=preds
    )
    print(f"  {leaf['code']:4s} | O={o:4.1f} M={m:4.1f} P={p:4.1f} | E={e:5.2f} дн, sigma={sd:4.2f} | {leaf['hours']:>3s} год")

desh = list(csv.DictReader(open("desharnais.csv", encoding="utf-8")))
fp_rates = [float(r["Effort"]) / float(r["PointsAjust"]) for r in desh if float(r["PointsAjust"]) > 0]
median_h_per_fp = sorted(fp_rates)[len(fp_rates) // 2]
est_fp = 30
print(f"Звірка з Desharnais (81 проєкт): медіана {median_h_per_fp:.1f} год/FP; для ~{est_fp} FP = {est_fp * median_h_per_fp:.0f} год (наш WBS: {total_hours} год)")

# R3. CPM
print("\n=== R3. КРИТИЧНИЙ ШЛЯХ (CPM) ===")
order = [r["code"] for r in leaves]
es, ef = {}, {}
for c in order:
    es[c] = max((ef[p] for p in pert[c]["preds"]), default=0.0)
    ef[c] = es[c] + pert[c]["e"]

project_duration = max(ef.values())
succs = {c: [] for c in order}
for c in order:
    for p in pert[c]["preds"]:
        succs[p].append(c)

ls, lf = {}, {}
for c in reversed(order):
    lf[c] = min((ls[s] for s in succs[c]), default=project_duration)
    ls[c] = lf[c] - pert[c]["e"]

crit_path = []
for c in order:
    slack = ls[c] - es[c]
    is_crit = abs(slack) < 1e-6
    if is_crit:
        crit_path.append(c)
    print(f"  {c:4s} | ES={es[c]:5.2f} EF={ef[c]:5.2f} LS={ls[c]:5.2f} LF={lf[c]:5.2f} | резерв={slack:5.2f} {'[CRIT]' if is_crit else ''}")
print(f"Очікувана тривалість за CPM (PERT E): {project_duration:.2f} роб. дн.")
print(f"Критичний шлях: {' -> '.join(crit_path)}")

# R4. Ризики і Монте-Карло
print("\n=== R4. РИЗИКИ ТА МОНТЕ-КАРЛО ===")
total_re = sum(p * l for _, p, l in risks)
print(f"Сумарна експозиція ризиків (RE): {total_re:.2f} дн.")

random.seed(SEED)
durations = []
for _ in range(RUNS):
    sim_ef = {}
    for c in order:
        d = random.triangular(pert[c]["o"], pert[c]["p"], pert[c]["m"])
        sim_ef[c] = max((sim_ef[p] for p in pert[c]["preds"]), default=0.0) + d
    base_dur = max(sim_ef.values())
    risk_extra = sum(loss for _, prob, loss in risks if random.random() < prob)
    durations.append(base_dur + risk_extra)

durations.sort()
p50 = durations[int(0.50 * RUNS)]
p80 = durations[int(0.80 * RUNS)]
p90 = durations[int(0.90 * RUNS)]
prob_on_time = sum(1 for d in durations if d <= DEADLINE_DAYS) / RUNS * 100
print(f"Монте-Карло ({RUNS} прогонів, seed={SEED}): P50={p50:.2f} дн., P80={p80:.2f} дн., P90={p90:.2f} дн.")
print(f"Ймовірність вкластися в дедлайн {DEADLINE_DAYS} роб. дн.: {prob_on_time:.1f}%")

# R5. Бюджет
print("\n=== R5. БЮДЖЕТ ===")
base_cost = total_hours * RATE
reserve_hours = round(total_hours * RESERVE_PCT)
reserve_cost = reserve_hours * RATE
total_budget = base_cost + reserve_cost
print(f"Базові роботи: {total_hours} год * {RATE} грн = {base_cost:,} грн")
print(f"Резерв ({int(RESERVE_PCT*100)}%): {reserve_hours} год * {RATE} грн = {reserve_cost:,} грн")
print(f"Разом: {total_hours + reserve_hours} год = {total_budget:,} грн (ліміт: {BUDGET_LIMIT:,} грн, запас: {BUDGET_LIMIT - total_budget:,} грн)")
