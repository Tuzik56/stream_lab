
from data import events
from random import Random


class Node:
    def __init__(self, key, value, level):
        self.key = key
        self.value = value
        self.forward = [None] * level


class SkipList:
    def __init__(self, p=0.5, max_level=12, seed=2026):
        self.p = p
        self.max_level = max_level
        self.rng = Random(seed)

        self.head = Node(None, None, max_level)
        self.level = 1

    def _random_level(self):
        level = 1

        while (
            level < self.max_level
            and self.rng.random() < self.p
        ):
            level += 1

        return level

    def _find_predecessors(self, key):
        update = [None] * self.max_level
        current = self.head

        for i in range(self.level - 1, -1, -1):

            while (
                current.forward[i] is not None
                and current.forward[i].key < key
            ):
                current = current.forward[i]

            update[i] = current

        return update

    def insert(self, key, value):
        update = self._find_predecessors(key)

        current = update[0].forward[0]

        if current is not None and current.key == key:
            current.value = value
            return

        new_level = self._random_level()

        if new_level > self.level:

            for i in range(self.level, new_level):
                update[i] = self.head

            self.level = new_level

        new_node = Node(key, value, new_level)

        for i in range(new_level):
            new_node.forward[i] = update[i].forward[i]
            update[i].forward[i] = new_node

    def search(self, key):
        update = self._find_predecessors(key)

        current = update[0].forward[0]

        if current is not None and current.key == key:
            return current.value

        return None

    def delete(self, key):
        update = self._find_predecessors(key)

        current = update[0].forward[0]

        if current is None or current.key != key:
            return False

        for i in range(len(current.forward)):
            update[i].forward[i] = current.forward[i]

        while (
            self.level > 1
            and self.head.forward[self.level - 1] is None
        ):
            self.level -= 1

        return True

    def items(self):
        result = []
        current = self.head.forward[0]

        while current is not None:
            result.append((current.key, current.value))
            current = current.forward[0]

        return result


sample = events[:2000]

reference = {
    e["timestamp"]: e["duration_ms"]
    for e in sample
}

rng = Random(2027)
rng.shuffle(sample)

print(f"Количество событий: {len(sample)}")

print(
    "Первые пять ключей после перемешивания:",
    [e["timestamp"] for e in sample[:5]]
)

skip_list = SkipList(
    p=0.5,
    max_level=12,
    seed=2026
)

for event in sample:
    skip_list.insert(
        event["timestamp"],
        event["duration_ms"]
    )

print(f"Количество уровней: {skip_list.level}")
print(f"Количество узлов: {len(skip_list.items())}")



print("\n" + "=" * 50)
print("Проверка поиска")

search_correct = True

for key in [0, 999, 1999, 99999]:

    actual = skip_list.search(key)
    expected = reference.get(key)
    correct = actual == expected

    search_correct = search_correct and correct

    print(
        f"Ключ {key}: "
        f"результат = {actual}, "
        f"эталон = {expected}, "
        f"совпадение = {correct}"
    )

print(f"Поиск корректен: {search_correct}")



print("\n" + "=" * 50)
print("Проверка упорядоченности")

before = skip_list.items()

keys = [key for key, value in before]

ordered = keys == sorted(keys)

all_correct = before == sorted(reference.items())

print("Первые 10 ключей:", keys[:10])
print("Последние 10 ключей:", keys[-10:])
print(f"Ключи упорядочены: {ordered}")
print(f"Все данные совпадают с эталоном: {all_correct}")



print("\n" + "=" * 50)
print("Проверка удаления ключа 999")

deleted = skip_list.delete(999)

after = skip_list.items()

expected_after = [
    (key, value)
    for key, value in before
    if key != 999
]

remaining_correct = after == expected_after
missing_correct = skip_list.search(999) is None

print(f"Удаление выполнено: {deleted}")
print(f"Поиск ключа 999: {skip_list.search(999)}")
print(f"Количество узлов после удаления: {len(after)}")
print(f"Удалённый ключ отсутствует: {missing_correct}")
print(f"Остальные данные не изменились: {remaining_correct}")



print("\n" + "=" * 50)
print("Проверка дублирующегося ключа")

old_value = skip_list.search(0)
old_count = len(skip_list.items())

skip_list.insert(0, 5000)

new_value = skip_list.search(0)
new_count = len(skip_list.items())

duplicate_correct = (
    new_value == 5000
    and old_count == new_count
)

print(f"Старое значение ключа 0: {old_value}")
print(f"Новое значение ключа 0: {new_value}")
print(f"Количество узлов до обновления: {old_count}")
print(f"Количество узлов после обновления: {new_count}")
print(f"Обновление корректно: {duplicate_correct}")

skip_list.insert(0, old_value)



print("\n" + "=" * 50)
print("Распределение узлов по уровням")

for i in range(skip_list.level):

    count = 0
    current = skip_list.head.forward[i]

    while current is not None:
        count += 1
        current = current.forward[i]

    print(f"Уровень {i}: {count} узлов")



print("\n" + "=" * 50)
print("Итоговые проверки")

print(f"Поиск: {search_correct}")
print(f"Упорядоченность: {ordered}")
print(f"Совпадение с эталоном: {all_correct}")
print(f"Удаление: {deleted and missing_correct}")
print(f"Сохранность остальных данных: {remaining_correct}")
print(f"Обновление ключа: {duplicate_correct}")

success = all([
    search_correct,
    ordered,
    all_correct,
    deleted,
    missing_correct,
    remaining_correct,
    duplicate_correct
])

print(f"\nВсе проверки пройдены: {success}")
