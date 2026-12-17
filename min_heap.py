"""만료 예약을 중간에서도 취소할 수 있는 배열 기반 최소 힙."""


class Handle:
    """예약 항목과 현재 배열 위치를 함께 보관한다."""

    def __init__(self, item, index):
        self.item = item
        self.index = index


class MinHeap:
    """push가 돌려준 핸들로 기존 예약을 O(log n)에 제거한다."""

    def __init__(self):
        self._items = [None] * 8
        self._count = 0

    def size(self):
        return self._count

    def peek(self):
        return self._items[0].item if self._count else None

    def push(self, item):
        if self._count == len(self._items):
            grown = [None] * (2 * self._count)
            for i in range(self._count):
                grown[i] = self._items[i]
            self._items = grown
        handle = Handle(item, self._count)
        self._items[self._count] = handle
        self._count += 1
        self._heapify_up(handle.index)
        return handle

    def pop(self):
        return self.remove(self._items[0]) if self._count else None

    def remove(self, handle):
        """빈자리를 마지막 항목으로 채운 뒤 위쪽 또는 아래쪽으로 복구한다."""
        i = handle.index
        if i < 0 or i >= self._count or self._items[i] is not handle:
            raise ValueError("유효하지 않은 예약입니다")
        self._count -= 1
        last = self._items[self._count]
        self._items[self._count] = None
        handle.index = -1
        if i < self._count:
            self._items[i] = last
            last.index = i
            if i and last.item < self._items[(i - 1) // 2].item:
                self._heapify_up(i)
            else:
                self._heapify_down(i)
        return handle.item

    def _swap(self, i, j):
        a = self._items
        a[i], a[j] = a[j], a[i]
        a[i].index, a[j].index = i, j

    def _heapify_up(self, i):
        while i:
            parent = (i - 1) // 2
            if self._items[parent].item <= self._items[i].item:
                break
            self._swap(i, parent)
            i = parent

    def _heapify_down(self, i):
        while 2 * i + 1 < self._count:
            child = 2 * i + 1
            a = self._items
            if child + 1 < self._count and a[child + 1].item < a[child].item:
                child += 1
            if a[i].item <= a[child].item:
                break
            self._swap(i, child)
            i = child
