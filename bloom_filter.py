
from data import events, hash64
import math


class BloomFilter:
    def __init__(self, m, k):
        self.m = m
        self.k = k
        self.bits = bytearray((m + 7) // 8)

    def _positions(self, key):
        h1 = hash64("h1:" + str(key))
        h2 = hash64("h2:" + str(key))

        for i in range(self.k):
            yield (h1 + i * h2) % self.m

    def add(self, key):
        for pos in self._positions(key):
            byte_index = pos // 8
            bit_index = pos % 8

            self.bits[byte_index] |= 1 << bit_index

    def contains(self, key):
        for pos in self._positions(key):
            byte_index = pos // 8
            bit_index = pos % 8

            if not (self.bits[byte_index] & (1 << bit_index)):
                return False

        return True


inserted = [e["event_id"] for e in events[:8000]]
not_inserted = [e["event_id"] for e in events[8000:]]

n = len(inserted)
k = 5

print("Задание 1. Bloom Filter")
print(f"Всего событий: {len(events)}")
print(f"Добавляемых элементов: {len(inserted)}")
print(f"Отсутствующих элементов: {len(not_inserted)}")


for m in [32768, 65536, 131072]:

    bloom = BloomFilter(m, k)

    for key in inserted:
        bloom.add(key)

    false_negatives = sum(
        not bloom.contains(key)
        for key in inserted
    )

    false_positives = sum(
        bloom.contains(key)
        for key in not_inserted
    )

    fp_rate = false_positives / len(not_inserted)

    theoretical = (1 - math.exp(-k * n / m)) ** k

    difference = abs(fp_rate - theoretical) * 100

    print("\n" + "=" * 50)
    print(f"Размер массива m: {m} бит")
    print(f"Количество хеш-функций k: {k}")
    print(f"Размер массива: {len(bloom.bits)} байт")
    print(f"Ложные отрицания: {false_negatives}")
    print(f"Ложные срабатывания: {false_positives}")
    print(f"Экспериментальная доля FP: {fp_rate:.4%}")
    print(f"Теоретическая вероятность FP: {theoretical:.4%}")
    print(f"Разница: {difference:.4f} п.п.")
