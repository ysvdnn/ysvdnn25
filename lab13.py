import os
import re


def hash_function(key, table_size):
    h = 0
    for ch in key:
            h = (h * 31 + ord(ch)) % table_size
    return h


def next_prime(n):
    if n < 2:
        return 2
    while True:
        is_prime = True
        for d in range(2, int(n ** 0.5) + 1):
            if n % d == 0:
                is_prime = False
                break
        if is_prime:
            return n
        n += 1


def read_words(filename):
    if not os.path.exists(filename):
        with open(filename, "w", encoding="utf-8") as f:
            f.write("Пример текста на русском языке and some English words для проверки хеш таблицы.")

    with open(filename, "r", encoding="utf-8") as f:
        text = f.read().lower()

    return re.findall(r"[а-яёa-z0-9]+", text)


def build_hash_table_open_addressing(words):
    unique_count = len(set(words))
    table_size = next_prime(max(11, unique_count * 2))
    table = [None] * table_size

    for word in words:
        idx = hash_function(word, table_size)
        steps = 0

        while steps < table_size:
            if table[idx] is None:
                table[idx] = [word, 1]
                break
            elif table[idx][0] == word:
                table[idx][1] += 1
                break
            else:
                idx = (idx + 1) % table_size
                steps += 1

    return table


def save_table_to_file(table, filename):
    table_size = len(table)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"Хеш-таблица с наложением (размер: {table_size})\n")
        f.write("-" * 55 + "\n")
        f.write(f"{'Индекс':<8} | {'Исх. хеш':<10} | {'Слово':<20} | {'Кол-во':<6}\n")
        f.write("-" * 55 + "\n")

        for i, item in enumerate(table):
            if item is None:
                f.write(f"{i:<8} | {'-':<10} | {'<пусто>':<20} | {'-':<6}\n")
            else:
                word, count = item
                orig_hash = hash_function(word, table_size)
                f.write(f"{i:<8} | {orig_hash:<10} | {word:<20} | {count:<6}\n")


def main():
    input_file = "алабай.txt"
    output_file = "output14.txt"

    words = read_words(input_file)
    if not words:
        print("Файл пуст или не содержит слов.")
        return

    table = build_hash_table_open_addressing(words)
    save_table_to_file(table, output_file)
    print(f"Готово! Обработано слов: {len(words)}. Таблица записана в '{output_file}'.")


if __name__ == "__main__":
    main()