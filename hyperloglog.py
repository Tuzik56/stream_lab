
from data import events, hash64
import math


class HyperLogLog:
    def __init__(self, p):
        self.p = p
        self.m = 2 ** p
        self.registers = bytearray(self.m)

    def add(self, key):
        h = hash64(key)

        remaining_bits = 64 - self.p

        index = h >> remaining_bits

        suffix = h & ((1 << remaining_bits) - 1)

        rho = remaining_bits - suffix.bit_length() + 1

        self.registers[index] = max(
            self.registers[index], rho
        )

    def count(self):
        alpha = 0.7213 / (1 + 1.079 / self.m)

        denominator = sum(
            2 ** (-r) for r in self.registers
        )

        estimate = alpha * self.m ** 2 / denominator

        V = self.registers.count(0)

        if estimate <= 2.5 * self.m and V > 0:
            estimate = self.m * math.log(self.m / V)

        return estimate


exact = len(set(e["user_id"] for e in events))

print(f"Всего событий: {len(events)}")
print(f"Точно уникальных пользователей: {exact}")

results = []

for p in [6, 8, 10]:

    hll = HyperLogLog(p)

    for event in events:
        hll.add(event["user_id"])

    estimate = hll.count()

    absolute_error = abs(estimate - exact)
    relative_error = absolute_error / exact * 100

    registers_before = hll.registers.copy()

    for event in events:
        hll.add(event["user_id"])

    repeated_estimate = hll.count()

    unchanged = (
        estimate == repeated_estimate
        and registers_before == hll.registers
    )

    print("\n" + "=" * 50)
    print(f"Параметр p: {p}")
    print(f"Количество регистров: {hll.m}")
    print(f"Размер массива: {len(hll.registers)} байт")
    print(f"Точное количество: {exact}")
    print(f"Оценка HLL: {estimate:.2f}")
    print(f"Абсолютная ошибка: {absolute_error:.2f}")
    print(f"Относительная ошибка: {relative_error:.4f}%")
    print(f"Пустых регистров: {hll.registers.count(0)}")
    print(f"Оценка после повторной вставки: "
          f"{repeated_estimate:.2f}")
    print(f"Результат не изменился: {unchanged}")

    results.append((
        p,
        hll.m,
        estimate,
        relative_error,
        unchanged
    ))


print("\n" + "=" * 65)
print("Итоговое сравнение")

print(
    f"{'p':>5}"
    f"{'Регистров':>12}"
    f"{'Оценка':>12}"
    f"{'Ошибка, %':>15}"
    f"{'Повтор':>12}"
)

for p, m, estimate, error, unchanged in results:
    print(
        f"{p:>5}"
        f"{m:>12}"
        f"{estimate:>12.2f}"
        f"{error:>15.4f}"
        f"{str(unchanged):>12}"
    )
