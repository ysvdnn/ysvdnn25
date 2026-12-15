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


def preorder_iterative(root):
    """Нерекурсивный прямой обход через стек. Возвращает строку обхода."""
    if root is None:
        return ""

    stack = [root]
    result = []

    while stack:
        node = stack.pop()
        result.append(str(node.value))

        # Сначала кладём правого, потом левого, чтобы левый обработался первым
        if node.right is not None:
            stack.append(node.right)
        if node.left is not None:
            stack.append(node.left)

    return " ".join(result)


def main():
    try:
        user_input = input("Введите дерево в линейно-скобочной записи: ").strip()
        if not user_input:
            print("Строка пустая")
            return

        root = parse_tree(user_input)
        traversal_str = preorder_iterative(root)
        print("Прямой обход (нерекурсивный):", traversal_str)

    except ValueError as e:
        print("Ошибка ввода:", e)


if __name__ == "__main__":
    main()