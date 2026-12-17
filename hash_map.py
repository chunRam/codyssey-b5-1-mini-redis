"""문자열 키를 받는 체이닝 해시맵."""
from linked_list import DoublyLinkedList


class HashMap:
    """버킷마다 (키, 값) 쌍을 연결한다. 빈 버킷은 처음 쓸 때 만든다."""

    def __init__(self):
        self._buckets = [None] * 8
        self._count = 0

    @property
    def capacity(self):
        return len(self._buckets)

    def index(self, key):
        """UTF-8 바이트를 순서대로 반영하고 하위 32비트만 유지한다."""
        h = 0
        for byte in key.encode("utf-8"):
            h = (31 * h + byte) & 0xffffffff
        return h % self.capacity

    @staticmethod
    def _find(bucket, key):
        node = bucket.head if bucket else None
        while node and node.data[0] != key:
            node = node.next
        return node

    def put(self, key, value):
        i = self.index(key)
        bucket = self._buckets[i]
        if bucket is None:
            bucket = self._buckets[i] = DoublyLinkedList()
        node = self._find(bucket, key)
        if node:
            node.data = (key, value)
            return
        bucket.insert_front((key, value))
        self._count += 1
        if self._count * 4 > self.capacity * 3:
            self._resize()

    def _resize(self):
        """키가 이미 고유하므로 새 버킷에 바로 연결하며 개수는 유지한다."""
        old = self._buckets
        self._buckets = [None] * (2 * len(old))
        for bucket in old:
            if bucket:
                for pair in bucket:
                    i = self.index(pair[0])
                    if self._buckets[i] is None:
                        self._buckets[i] = DoublyLinkedList()
                    self._buckets[i].insert_front(pair)

    def get(self, key):
        node = self._find(self._buckets[self.index(key)], key)
        return node.data[1] if node else None

    def contains(self, key):
        return self._find(self._buckets[self.index(key)], key) is not None

    def remove(self, key):
        bucket = self._buckets[self.index(key)]
        node = self._find(bucket, key)
        if node:
            self._count -= 1
            return bucket.remove_node(node)[1]
        return None

    def keys(self):
        """키를 하나씩 반환한다. 순서는 버킷 배치에 따라 달라진다."""
        for bucket in self._buckets:
            if bucket:
                for key, _ in bucket:
                    yield key

    def size(self):
        return self._count
