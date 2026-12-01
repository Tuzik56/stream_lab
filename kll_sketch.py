
from data import events
from random import Random
import math


class KLLSketch:
    def __init__(self, k, seed=2026):
        self.k = k
        self.rng = Random(seed)
        self.levels = [[]]
        self.n = 0

    def _capacity(self, i):
        H = len(self.levels) - 1

        return max(
            8,
            math.floor(self.k * (2 / 3) ** (H - i))
        )

    def _compact(self, i):
        values = sorted(self.levels[i])

        remaining = []

        if len(values) % 2 == 1:
            remaining.append(values.pop())

        offset = self.rng.randrange(2)

        promoted = values[offset::2]

        self.levels[i] = remaining

        if i + 1 == len(self.levels):
            self.levels.append([])

        self.levels[i + 1].extend(promoted)

    def add(self, value):
        self.levels[0].append(value)
        self.n += 1

        while True:
            overflow = False

            for i in range(len(self.levels)):
                if len(self.levels[i]) > self._capacity(i):
                    self._compact(i)
                    overflow = True
                    break

            if not overflow:
                break

    def quantile(self, q):
        if not 0 <= q <= 1:
            raise ValueError("q must be between 0 and 1")

        if self.n == 0:
            return None

        weighted = []

        for i, level in enumerate(self.levels):
            weight = 2 ** i

            for value in level:
                weighted.append((value, weight))

        weighted.sort(key=lambda pair: pair[0])

        target = max(1, math.ceil(q * self.n))

        cumulative = 0

        for value, weight in weighted:
            cumulative += weight

            if cumulative >= target:
                return value

    def stored_count(self):
        return sum(len(level) for level in self.levels)

    def total_weight(self):
        return sum(
            len(level) * 2 ** i
            for i, level in enumerate(self.levels)
        )


durations = [e["duration_ms"] for e in events]
N = len(durations)

sorted_durations = sorted(durations)

quantiles = [0.50, 0.90, 0.95]

exact = {
    q: sorted_durations[math.ceil(q * N) - 1]
    for q in quantiles
}

print(f"Всего измерений: {N}")

print("\nТочные процентили:")

for q in quantiles:
    print(f"P{int(q * 100)} = {exact[q]} мс")

results = []

for k in [64, 128, 256]:

    sketch = KLLSketch(k, seed=2026)

    for value in durations:
        sketch.add(value)

    stored = sketch.stored_count()
    mass = sketch.total_weight()
    mass_correct = mass == N

    print("\n" + "=" * 60)
    print(f"Параметр k: {k}")
    print(f"Количество уровней: {len(sketch.levels)}")
    print(f"Сохранено элементов: {stored}")
    print(f"Доля сохранённых: {stored / N:.2%}")
    print(f"Суммарная масса: {mass}")
    print(f"Инвариант выполняется: {mass_correct}")

    assert mass_correct, "Нарушение сохранения массы"

    print("\nСостояние уровней:")

    for i, level in enumerate(sketch.levels):
        print(
            f"Уровень {i}: "
            f"элементов = {len(level)}, "
            f"ёмкость = {sketch._capacity(i)}, "
            f"вес = {2 ** i}"
        )

    print(
        f"\n{'Процентиль':<15}"
        f"{'Точно':>10}"
        f"{'Оценка':>10}"
        f"{'Ошибка':>10}"
    )

    estimates = {}
    errors = {}

    for q in quantiles:
        estimated = sketch.quantile(q)
        error = abs(estimated - exact[q])

        estimates[q] = estimated
        errors[q] = error

        print(
            f"{'P' + str(int(q * 100)):<15}"
            f"{exact[q]:>10}"
            f"{estimated:>10}"
            f"{error:>10}"
        )

    results.append((k, stored, estimates, errors))


print("\n" + "=" * 85)
print("Итоговое сравнение")

print(
    f"{'k':>5}"
    f"{'Сохранено':>12}"
    f"{'P50':>8}"
    f"{'Ошибка':>9}"
    f"{'P90':>8}"
    f"{'Ошибка':>9}"
    f"{'P95':>8}"
    f"{'Ошибка':>9}"
)

for k, stored, estimates, errors in results:
    print(
        f"{k:>5}"
        f"{stored:>12}"
        f"{estimates[0.50]:>8}"
        f"{errors[0.50]:>9}"
        f"{estimates[0.90]:>8}"
        f"{errors[0.90]:>9}"
        f"{estimates[0.95]:>8}"
        f"{errors[0.95]:>9}"
    )


print("\n" + "=" * 60)
print("Влияние seed при k = 128")

for seed in [2026, 2027, 2028]:

    sketch = KLLSketch(128, seed=seed)

    for value in durations:
        sketch.add(value)

    print(
        f"seed = {seed}: "
        f"P50 = {sketch.quantile(0.50)}, "
        f"P90 = {sketch.quantile(0.90)}, "
        f"P95 = {sketch.quantile(0.95)}, "
        f"масса = {sketch.total_weight()}"
    )
