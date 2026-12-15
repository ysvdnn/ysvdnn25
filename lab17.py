class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def parse_tree(s):
    s = s.replace(" ", "")
    if not s:
        return None
    pos = [0]

    def parse_node():
        if pos[0] >= len(s) or s[pos[0]] in ',)':
            return None

        start = pos[0]
        if s[pos[0]] == '-':
            pos[0] += 1
        while pos[0] < len(s) and s[pos[0]].isdigit():
            pos[0] += 1

        if pos[0] == start or (pos[0] == start + 1 and s[start] == '-'):
            raise ValueError(f"Ожидалось число на позиции {start}")

        node = Node(int(s[start:pos[0]]))

        if pos[0] < len(s) and s[pos[0]] == '(':
            pos[0] += 1
            node.left = parse_node()
            if pos[0] < len(s) and s[pos[0]] == ',':
                pos[0] += 1
                node.right = parse_node()
            if pos[0] >= len(s) or s[pos[0]] != ')':
                raise ValueError("Не хватает закрывающей скобки ')'")
            pos[0] += 1

        return node

    root = parse_node()
    if pos[0] != len(s):
        raise ValueError(f"Лишние символы в конце строки: '{s[pos[0]:]}'")
    return root


def to_bracket_string(node):
    """Переводит дерево обратно в линейно-скобочную запись."""
    if node is None:
        return ""
    if node.left is None and node.right is None:
        return str(node.value)
    return f"{node.value} ({to_bracket_string(node.left)}, {to_bracket_string(node.right)})"


def search_bst(node, val):
    """Поиск вершины в БДП."""
    if node is None:
        return False
    if val == node.value:
        return True
    if val < node.value:
        return search_bst(node.left, val)
    return search_bst(node.right, val)


def insert_bst(node, val):
    """Добавление вершины в БДП."""
    if node is None:
        return Node(val)
    if val < node.value:
        node.left = insert_bst(node.left, val)
    elif val > node.value:
        node.right = insert_bst(node.right, val)
    return node


def delete_bst(node, val):
    """Удаление вершины из БДП (3 случая)."""
    if node is None:
        return None

    if val < node.value:
        node.left = delete_bst(node.left, val)
    elif val > node.value:
        node.right = delete_bst(node.right, val)
    else:
        # Случай 1 и 2: нет детей или только один ребёнок
        if node.left is None:
            return node.right
        if node.right is None:
            return node.left

        # Случай 3: оба ребёнка есть -> ищем минимум в правом поддереве
        min_node = node.right
        while min_node.left is not None:
            min_node = min_node.left

        node.value = min_node.value
        node.right = delete_bst(node.right, min_node.value)

    return node


def main():
    try:
        user_input = input("Введите БДП в линейно-скобочной записи: ").strip()
        root = parse_tree(user_input) if user_input else None
    except ValueError as e:
        print("Ошибка ввода дерева:", e)
        return

    while True:
        print("\n--- Меню БДП ---")
        print("1. Поиск вершины")
        print("2. Добавление вершины")
        print("3. Удаление вершины")
        print("0. Выход и вывод дерева")

        choice = input("Выберите действие: ").strip()

        if choice == '1':
            try:
                val = int(input("Введите значение для поиска: "))
                if search_bst(root, val):
                    print(f"Вершина {val} найдена в дереве.")
                else:
                    print(f"Вершина {val} НЕ найдена.")
            except ValueError:
                print("Ошибка: введите целое число.")

        elif choice == '2':
            try:
                val = int(input("Введите значение для добавления: "))
                if search_bst(root, val):
                    print(f"Вершина {val} уже есть в дереве.")
                else:
                    root = insert_bst(root, val)
                    print(f"Вершина {val} добавлена.")
            except ValueError:
                print("Ошибка: введите целое число.")

        elif choice == '3':
            try:
                val = int(input("Введите значение для удаления: "))
                if not search_bst(root, val):
                    print(f"Вершина {val} отсутствует в дереве.")
                else:
                    root = delete_bst(root, val)
                    print(f"Вершина {val} удалена.")
            except ValueError:
                print("Ошибка: введите целое число.")

        elif choice == '0':
            print("\nИтоговое БДП (линейно-скобочная запись):")
            print(to_bracket_string(root) if root else "<дерево пусто>")
            break

        else:
            print("Неверный пункт меню, выберите 0, 1, 2 или 3.")


if __name__ == "__main__":
    main()