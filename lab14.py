import os
import re


def hash_function(key, table_size):
    """Полиномиальная хеш-функция для строки."""
    h = 0
    for ch in key:
        h = (h * 31 + ord(ch)) % table_size
    return h


def read_words(filename):
    """Читает слова на русском и английском из текстового файла."""
    if not os.path.exists(filename):
        with open(filename, "w", encoding="utf-8") as f:
            f.write("Пример текста на русском языке and some English words для проверки хеш таблицы.")

    with open(filename, "r", encoding="utf-8") as f:
        text = f.read().lower()

    return re.findall(r"[а-яёa-z0-9]+", text)


def build_hash_table_chaining(words, table_size=17):
    """Создаёт хеш-таблицу со списками (метод цепочек)."""
    table = [[] for _ in range(table_size)]

    for word in words:
        idx = hash_function(word, table_size)
        bucket = table[idx]

        found = False
        for item in bucket:
            if item[0] == word:
                item[1] += 1
                found = True
                break

        if not found:
            bucket.append([word, 1])

    return table


def save_table_to_file(table, filename):
    """Записывает хеш-таблицу со списками в результирующий файл."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"Хеш-таблица со списками (размер: {len(table)})\n")
        f.write("-" * 60 + "\n")
        f.write(f"{'Индекс':<8} | {'Цепочка элементов (слово: кол-во)'}\n")
        f.write("-" * 60 + "\n")

        for i, bucket in enumerate(table):
            if not bucket:
                f.write(f"{i:<8} | <пусто>\n")
            else:
                chain_str = " -> ".join(f"{word} ({count})" for word, count in bucket)
                f.write(f"{i:<8} | {chain_str}\n")


def main():
    input_file = "input.txt"
    output_file = "output15.txt"

    words = read_words(input_file)
    if not words:
        print("Файл пуст или не содержит слов.")
        return

    table = build_hash_table_chaining(words, table_size=17)
    save_table_to_file(table, output_file)
    print(f"Готово! Обработано слов: {len(words)}. Таблица записана в '{output_file}'.")


if __name__ == "__main__":
    main()