
from data import events, hash64
from collections import Counter
from statistics import median
from random import Random


class CountSketch:
    def __init__(self, width, depth, seed=2026):
        self.width = width
        self.depth = depth
        self.seed = seed

        self.table = [
            [0] * width
            for _ in range(depth)
        ]

    def _bucket(self, key, j):
        h = hash64(f"{self.seed}:bucket:{j}:{key}")
        return h % self.width

    def _sign(self, key, j):
        h = hash64(f"{self.seed}:sign:{j}:{key}")
        return 1 if h % 2 == 0 else -1

    def add(self, key, delta=1):
        for j in range(self.depth):
            col = self._bucket(key, j)
            sign = self._sign(key, j)

            self.table[j][col] += sign * delta

    def estimate(self, key):
        estimates = []

        for j in range(self.depth):
            col = self._bucket(key, j)
            sign = self._sign(key, j)

            value = sign * self.table[j][col]
            estimates.append(value)

        return median(estimates)


exact = Counter(e["user_id"] for e in events)

rng = Random(2026)

required = ["user_0000", "user_1000"]

other_users = sorted(
    user for user in exact
    if user not in required
)

sample = required + rng.sample(other_users, 20)

print(f"Всего событий: {len(events)}")
print(f"Уникальных пользователей: {len(exact)}")
print(f"user_0000: {exact['user_0000']}")
print(f"user_1000: {exact['user_1000']}")

results = []

for width in [64, 256, 1024]:

    depth = 5

    sketch = CountSketch(width, depth, seed=2026)

    for event in events:
        sketch.add(event["user_id"], delta=1)

    print("\n" + "=" * 65)
    print(f"width = {width}, depth = {depth}")
    print(f"Количество счётчиков: {width * depth}")

    print(
        f"{'Пользователь':<15}"
        f"{'Точно':>10}"
        f"{'Оценка':>10}"
        f"{'Ошибка':>10}"
    )

    errors = []

    for user in sample:
        true_count = exact[user]
        estimated = sketch.estimate(user)

        error = abs(estimated - true_count)
        errors.append(error)

        print(
            f"{user:<15}"
            f"{true_count:>10}"
            f"{estimated:>10}"
            f"{error:>10}"
        )

    mae = sum(errors) / len(errors)

    print(f"\nMAE: {mae:.4f}")

    results.append((width, depth, mae))


print("\n" + "=" * 50)
print("Итоговое сравнение")

print(
    f"{'Width':>10}"
    f"{'Depth':>10}"
    f"{'Счётчиков':>12}"
    f"{'MAE':>12}"
)

for width, depth, mae in results:
    print(
        f"{width:>10}"
        f"{depth:>10}"
        f"{width * depth:>12}"
        f"{mae:>12.4f}"
    )
