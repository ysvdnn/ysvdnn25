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


def preorder(node, result):
    """Прямой обход: Корень -> Левое -> Правое."""
    if node is None:
        return
    result.append(node.value)
    preorder(node.left, result)
    preorder(node.right, result)


def inorder(node, result):
    """Центральный обход: Левое -> Корень -> Правое."""
    if node is None:
        return
    inorder(node.left, result)
    result.append(node.value)
    inorder(node.right, result)


def postorder(node, result):
    """Концевой обход: Левое -> Правое -> Корень."""
    if node is None:
        return
    postorder(node.left, result)
    postorder(node.right, result)
    result.append(node.value)


def main():
    try:
        user_input = input("Введите дерево в линейно-скобочной записи: ").strip()
        if not user_input:
            print("Строка пустая")
            return

        root = parse_tree(user_input)

        res_pre, res_in, res_post = [], [], []
        preorder(root, res_pre)
        inorder(root, res_in)
        postorder(root, res_post)

        print("Прямой обход:     ", *res_pre)
        print("Центральный обход:", *res_in)
        print("Концевой обход:   ", *res_post)

    except ValueError as e:
        print("Ошибка ввода:", e)


if __name__ == "__main__":
    main()