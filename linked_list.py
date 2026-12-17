"""체이닝 버킷과 최근 사용 순서에 공통으로 쓰는 이중 연결 리스트."""


class Node:
    """data와 양쪽 이웃을 기억한다. owner는 잘못된 이중 삭제를 막는다."""

    def __init__(self, data):
        self.data = data
        self.prev = self.next = self.owner = None


class DoublyLinkedList:
    """노드를 이미 알고 있을 때 탐색 없이 양 끝과 이웃만 수정한다."""

    def __init__(self):
        self.head = self.tail = None

    def _link(self, left, node, right):
        node.prev, node.next, node.owner = left, right, self
        if left is None:
            self.head = node
        else:
            left.next = node
        if right is None:
            self.tail = node
        else:
            right.prev = node
        return node

    def insert_front(self, data):
        return self._link(None, Node(data), self.head)

    def insert_back(self, data):
        return self._link(self.tail, Node(data), None)

    def remove_node(self, node):
        """양옆을 이어 붙이고, 분리한 노드의 데이터를 반환한다."""
        if node.owner is not self:
            raise ValueError("이 리스트에 속하지 않는 노드입니다")
        left, right = node.prev, node.next
        if left is None:
            self.head = right
        else:
            left.next = right
        if right is None:
            self.tail = left
        else:
            right.prev = left
        node.prev = node.next = node.owner = None
        return node.data

    def remove_front(self):
        return self.remove_node(self.head) if self.head else None

    def remove_back(self):
        return self.remove_node(self.tail) if self.tail else None

    def move_to_front(self, node):
        """같은 노드를 재사용하므로 외부에서 보관한 참조가 유지된다."""
        if node is not self.head:
            self.remove_node(node)
            self._link(None, node, self.head)

    def __iter__(self):
        current = self.head
        while current:
            yield current.data
            current = current.next
