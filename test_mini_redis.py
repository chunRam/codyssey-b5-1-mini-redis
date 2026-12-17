"""네트워크나 실시간 대기 없이 경계 시각과 내부 구조를 검사한다."""
from pathlib import Path
import subprocess
import sys
import unittest

from hash_map import HashMap
from linked_list import DoublyLinkedList
from min_heap import MinHeap
from mini_redis import run_line
from store import SECOND, Store


class StructureTests(unittest.TestCase):
    def test_neighbors_and_ends(self):
        chain = DoublyLinkedList()
        self.assertIsNone(chain.remove_front())
        self.assertIsNone(chain.remove_back())
        b = chain.insert_back("b")
        a = chain.insert_front("a")
        c = chain.insert_back("c")
        self.assertIs(b.prev, a)
        self.assertIs(b.next, c)
        chain.move_to_front(b)
        self.assertIs(chain.head, b)
        self.assertIsNone(b.prev)
        self.assertIs(c.prev, a)
        self.assertEqual(chain.remove_node(a), "a")
        self.assertIs(c.prev, b)
        self.assertIs(b.next, c)
        self.assertEqual(chain.remove_back(), "c")
        self.assertIs(chain.tail, b)
        self.assertEqual(chain.remove_front(), "b")
        self.assertIsNone(chain.head)
        self.assertIsNone(chain.tail)

    def test_chain(self):
        m = HashMap()
        self.assertEqual(m.index("a"), m.index("i"))
        for k in "aiq":
            m.put(k, k.upper())
        self.assertEqual(m.remove("i"), "I")
        self.assertFalse(m.contains("i"))
        self.assertTrue(m.contains("a"))
        self.assertEqual(m.get("a"), "A")
        self.assertEqual(m.get("q"), "Q")
        self.assertEqual(m.size(), 2)
        self.assertIsNone(m.remove("missing"))

    def test_resize_threshold(self):
        m = HashMap()
        for k in "abcdef":
            m.put(k, k)
        m.put("a", "new")
        self.assertEqual((m.size(), m.capacity), (6, 8))
        m.put("i", "i")
        self.assertEqual((m.size(), m.capacity, m.index("i")), (7, 16, 9))
        self.assertEqual(m.get("a"), "new")
        self.assertEqual("".join(sorted(m.keys())), "abcdefi")

    def test_heap_handles_and_growth(self):
        heap = MinHeap()
        self.assertIsNone(heap.pop())
        self.assertIsNone(heap.peek())
        handles = [None] * 101
        for i in range(101):
            handles[i] = heap.push(((i * 37) % 101, str(i)))
        for i in range(0, 101, 3):
            self.assertEqual(heap.remove(handles[i])[1], str(i))
        self.assertEqual(heap.size(), 67)
        for item in sorted(h.item for h in handles if h.index >= 0):
            self.assertEqual(heap.peek(), item)
            self.assertEqual(heap.pop(), item)
        self.assertEqual(heap.size(), 0)

    def test_equal_time(self):
        h = MinHeap()
        h.push((1, "z"))
        h.push((1, "a"))
        self.assertEqual(h.pop(), (1, "a"))
        self.assertEqual(h.peek(), (1, "z"))


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.db = Store(lambda: self.now)

    def cmd(self, line, expected="OK"):
        self.assertEqual(run_line(self.db, line), expected, line)

    def test_strings(self):
        self.cmd('set X "Kim Min"')
        self.cmd('GET X', '"Kim Min"')
        self.cmd('GET x', '(nil)')
        self.cmd('EXISTS X', '(integer) 1')
        self.cmd('KEYS', '1. "X"')
        self.cmd('DBSIZE', '(integer) 1')
        self.cmd('DEL X', '(integer) 1')
        self.cmd('DEL X', '(integer) 0')
        self.cmd('EXISTS X', '(integer) 0')
        self.cmd('KEYS', '(empty array)')

    def test_quotes(self):
        self.cmd('SET "" ""')
        self.cmd('GET ""', '""')
        self.cmd(r'SET "a b" "say \"hi\""')
        self.cmd('GET "a b"', r'"say \"hi\""')
        self.cmd('SET k "broken', '(error) ERR syntax error')

    def test_cli(self):
        self.cmd("  ", "")
        self.cmd("exit", None)
        self.cmd("QUIT", None)
        self.cmd("HELLO", "(error) ERR unknown command 'HELLO'")
        self.cmd("GET", "(error) ERR wrong number of arguments for 'GET' command")
        self.cmd("KEYS *", "(error) ERR wrong number of arguments for 'KEYS' command")
        self.cmd("INFO disk", "(error) ERR syntax error")
        self.cmd("CONFIG GET maxmemory 2", "(error) ERR syntax error")

    def test_integers(self):
        for token in ("abc", "-1", "3.0", "1_2", "9223372036854775808", "9" * 5000):
            self.cmd("CONFIG SET maxmemory " + token,
                     "(error) ERR value is not an integer or out of range")
        self.cmd("EXPIRE a nope", "(error) ERR value is not an integer or out of range")
        self.cmd("CONFIG SET maxmemory +0004")
        self.assertEqual(self.db.maxmemory, 4)

    def test_utf8_overwrite(self):
        self.cmd("SET 가 한글")
        self.cmd("INFO memory", "used_memory:9\nmaxmemory:0\nevicted_keys:0")
        self.cmd("SET 가 x")
        self.cmd("INFO memory", "used_memory:4\nmaxmemory:0\nevicted_keys:0")
        self.cmd("DEL 가", "(integer) 1")
        self.assertEqual(self.db.used_memory, 0)

    def test_oom_preserves_state(self):
        self.cmd("CONFIG SET maxmemory 4")
        self.cmd("SET k 한")
        self.cmd("EXPIRE k 7", "(integer) 1")
        for line in ("SET k 한글", "SET big AA"):
            self.cmd(line, "(error) OOM command not allowed when used_memory > 'maxmemory'")
        self.cmd("GET k", '"한"')
        self.cmd("TTL k", "(integer) 7")
        self.cmd("INFO memory", "used_memory:4\nmaxmemory:4\nevicted_keys:0")

    def test_only_successful_reads_and_writes_move(self):
        self.cmd("CONFIG SET maxmemory 4")
        self.cmd("SET a A")
        self.cmd("SET b B")
        self.cmd("GET a", '"A"')
        self.cmd("EXISTS b", "(integer) 1")
        self.cmd("GET c", "(nil)")
        self.cmd("EXPIRE b 6", "(integer) 1")
        self.cmd("TTL b", "(integer) 6")
        self.cmd("SET c C")
        self.cmd("GET b", "(nil)")
        self.assertEqual(self.db.deadlines.size(), 0)
        self.cmd("SET a Z")
        self.cmd("SET d D")
        self.cmd("GET c", "(nil)")
        self.cmd("INFO memory", "used_memory:4\nmaxmemory:4\nevicted_keys:2")

    def test_multiple_evictions(self):
        for key in "abc":
            self.cmd(f"SET {key} 1")
        self.cmd("CONFIG SET maxmemory 6")
        self.cmd("SET d 12345")
        self.cmd("KEYS", '1. "d"')
        self.cmd("INFO memory", "used_memory:6\nmaxmemory:6\nevicted_keys:3")
        self.cmd("CONFIG SET maxmemory 0")
        self.cmd("SET foo 1234567890")
        self.cmd("DBSIZE", "(integer) 2")

    def test_deadline(self):
        self.cmd("EXPIRE gone 1", "(integer) 0")
        self.cmd("SET a A")
        self.cmd("TTL a", "(integer) -1")
        self.cmd("EXPIRE a 3", "(integer) 1")
        self.now = 3 * SECOND - 1
        self.cmd("TTL a", "(integer) 0")
        self.cmd("GET a", '"A"')
        self.now += 1
        self.cmd("GET a", "(nil)")
        self.cmd("TTL a", "(integer) -2")
        self.assertIsNone(self.db.recent.head)
        self.cmd("INFO memory", "used_memory:0\nmaxmemory:0\nevicted_keys:0")

    def test_renewal_and_reset(self):
        self.cmd("SET a 1")
        self.cmd("EXPIRE a 1", "(integer) 1")
        self.cmd("EXPIRE a 8", "(integer) 1")
        self.assertEqual(self.db.deadlines.size(), 1)
        self.now += SECOND
        self.cmd("GET a", '"1"')
        self.cmd("TTL a", "(integer) 7")
        self.cmd("SET a 2")
        self.cmd("TTL a", "(integer) -1")
        self.assertEqual(self.db.deadlines.size(), 0)
        self.now += 10 * SECOND
        self.cmd("GET a", '"2"')

    def test_delete_and_reuse(self):
        self.cmd("SET x 1")
        self.cmd("EXPIRE x 1", "(integer) 1")
        self.cmd("DEL x", "(integer) 1")
        self.assertEqual(self.db.deadlines.size(), 0)
        self.assertIsNone(self.db.recent.tail)
        self.cmd("SET x 2")
        self.now += SECOND
        self.cmd("GET x", '"2"')

    def test_immediate_expiry(self):
        for sec in ("0", "-2"):
            self.cmd("SET x 1")
            self.cmd("EXPIRE x " + sec, "(integer) 1")
            self.cmd("TTL x", "(integer) -2")

    def test_expire_before_eviction(self):
        self.cmd("CONFIG SET maxmemory 4")
        self.cmd("SET a A")
        self.cmd("SET b B")
        self.cmd("EXPIRE b 1", "(integer) 1")
        self.now += SECOND
        self.cmd("SET c C")
        self.cmd("GET a", '"A"')
        self.cmd("INFO memory", "used_memory:4\nmaxmemory:4\nevicted_keys:0")

    def test_bulk_expiry_after_resize(self):
        for i in range(200):
            self.cmd(f"SET k{i} v")
            self.cmd(f"EXPIRE k{i} {i % 2 + 1}", "(integer) 1")
        self.now += SECOND
        self.cmd("DBSIZE", "(integer) 100")
        self.cmd("GET k199", '"v"')
        self.now += SECOND
        self.cmd("KEYS", "(empty array)")
        self.assertEqual(self.db.used_memory, 0)
        self.assertIsNone(self.db.recent.head)


class ReplTests(unittest.TestCase):
    """실제 프로그램에서 입력, 프롬프트, 오류 후 계속 실행과 종료를 검사한다."""

    def test_prompt_recovery_and_exit(self):
        script = Path(__file__).with_name("mini_redis.py")
        for stop in ("exit", "quit"):
            with self.subTest(stop=stop):
                result = subprocess.run(
                    [sys.executable, "-B", "-X", "utf8", str(script)],
                    input=f'GET\nSET k "한 글"\nGET k\n{stop}\nGET k\n',
                    capture_output=True, encoding="utf-8", timeout=5, check=True,
                )
                self.assertEqual(result.stderr, "")
                self.assertEqual(
                    result.stdout,
                    "mini-redis> (error) ERR wrong number of arguments for 'GET' command\n"
                    "mini-redis> OK\n"
                    'mini-redis> "한 글"\n'
                    "mini-redis> ",
                )


if __name__ == "__main__":
    unittest.main()
