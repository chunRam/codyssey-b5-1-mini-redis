"""문자열 저장, 사용 순서, 만료 시각, 바이트 회계를 한곳에서 관리한다."""
from time import monotonic_ns

from hash_map import HashMap
from linked_list import DoublyLinkedList
from min_heap import MinHeap

SECOND = 1_000_000_000
OOM = "(error) OOM command not allowed when used_memory > 'maxmemory'"


class Entry:
    """해시맵 조회 한 번으로 사용 순서 노드와 만료 예약을 찾는다."""

    def __init__(self, key, node):
        self.key = key
        self.node = node
        self.timer = None
        self.value = ""
        self.nbytes = 0


class Store:
    """각 명령은 시작 시각에 이미 만료된 키를 먼저 정리한다."""

    def __init__(self, clock=monotonic_ns):
        self.clock = clock
        self.data = HashMap()
        self.recent = DoublyLinkedList()
        self.deadlines = MinHeap()
        self.used_memory = self.maxmemory = self.evicted_keys = 0

    def _cancel(self, entry):
        if entry.timer is not None:
            self.deadlines.remove(entry.timer)
            entry.timer = None

    def _delete(self, entry):
        """삭제 원인에 관계없이 네 곳의 상태를 일치시킨다."""
        self._cancel(entry)
        self.recent.remove_node(entry.node)
        self.data.remove(entry.key)
        self.used_memory -= entry.nbytes

    def _purge(self):
        now = self.clock()
        while self.deadlines.size() and self.deadlines.peek()[0] <= now:
            key = self.deadlines.peek()[1]
            self._delete(self.data.get(key))
        return now

    def _write(self, key, value, entry):
        size = len(key.encode("utf-8")) + len(value.encode("utf-8"))
        if self.maxmemory and size > self.maxmemory:
            return OOM
        if entry is None:
            entry = Entry(key, self.recent.insert_front(key))
            self.data.put(key, entry)
        else:
            self._cancel(entry)
            self.used_memory -= entry.nbytes
            self.recent.move_to_front(entry.node)
        entry.value, entry.nbytes = value, size
        self.used_memory += size
        while self.maxmemory and self.used_memory > self.maxmemory:
            victim = self.recent.tail.data
            self._delete(self.data.get(victim))
            self.evicted_keys += 1
        return "OK"

    def execute(self, command, *args):
        """CLI에서 검증한 명령을 실행한다. 정수·문자열 표시는 여기서 결정한다."""
        now = self._purge()
        if command == "CONFIG":
            self.maxmemory = args[2]
            return "OK"
        if command == "INFO":
            return (f"used_memory:{self.used_memory}\nmaxmemory:{self.maxmemory}"
                    f"\nevicted_keys:{self.evicted_keys}")
        if command == "DBSIZE":
            return integer(self.data.size())
        if command == "KEYS":
            rows = (f"{i}. {quote(k)}" for i, k in enumerate(self.data.keys(), 1))
            return "\n".join(rows) or "(empty array)"

        key = args[0]
        entry = self.data.get(key)
        if command == "SET":
            return self._write(key, args[1], entry)
        if command == "GET":
            if entry is None:
                return "(nil)"
            result = quote(entry.value)
            self.recent.move_to_front(entry.node)
            return result
        if command == "EXISTS":
            return integer(int(entry is not None))
        if command == "TTL":
            if entry is None:
                return integer(-2)
            if entry.timer is None:
                return integer(-1)
            return integer((entry.timer.item[0] - now) // SECOND)
        if command == "DEL" or command == "EXPIRE":
            if entry is None:
                return integer(0)
            if command == "DEL" or args[1] <= 0:
                self._delete(entry)
            else:
                self._cancel(entry)
                entry.timer = self.deadlines.push((now + args[1] * SECOND, key))
            return integer(1)
        raise ValueError(command)


def integer(n):
    return f"(integer) {n}"


def quote(value):
    return '"' + value.replace('\\', '\\\\').replace('"', '\\"') + '"'
