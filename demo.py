"""README의 평가 순서대로 실제 명령을 실행하고 결과를 대조하는 시연 도구."""
import argparse
import time

from mini_redis import run_line
from store import Store


def check(actual, expected):
    if actual != expected:
        raise RuntimeError(f"예상 {expected!r}, 실제 {actual!r}")


def show(db, command, expected, order=False):
    """CLI와 같은 입력 처리기를 거친 결과를 출력하고 예상값을 검사한다."""
    print(f"mini-redis> {command}")
    actual = run_line(db, command)
    print(actual)
    if isinstance(expected, tuple):
        if actual not in expected:
            raise RuntimeError(f"예상 범위 {expected!r}, 실제 {actual!r}")
    else:
        check(actual, expected)
    if order:
        print("    최근 → 오래된 순서  ", " → ".join(db.recent), " |", db.used_memory, "B")


def basics(db):
    show(db, 'SET student "Kim Min"', "OK")
    show(db, "GET student", '"Kim Min"')
    show(db, "EXISTS student", "(integer) 1")
    show(db, "DBSIZE", "(integer) 1")
    show(db, "KEYS", '1. "student"')
    show(db, "DEL student", "(integer) 1")
    show(db, "GET student", "(nil)")
    show(db, "DBSIZE", "(integer) 0")
    show(db, "KEYS", "(empty array)")


def lru(db):
    show(db, "CONFIG SET maxmemory 30", "OK")
    show(db, "SET user:1 Alice", "OK", True)
    show(db, "SET user:2 Bob", "OK", True)
    show(db, "GET user:1", '"Alice"', True)
    show(db, "SET user:3 Charlie", "OK", True)
    show(db, "GET user:2", "(nil)", True)
    show(db, "INFO memory", "used_memory:24\nmaxmemory:30\nevicted_keys:1")


def memory(db):
    show(db, "CONFIG SET maxmemory 30", "OK")
    show(db, "SET user:1 Alice", "OK")
    show(db, "SET user:2 Bob", "OK")
    show(db, "SET user:3 Charlie", "OK")
    show(db, "GET user:1", "(nil)")
    show(db, "INFO memory", "used_memory:22\nmaxmemory:30\nevicted_keys:1")
    show(db, "SET k 한", "OK")
    show(db, "INFO memory", "used_memory:26\nmaxmemory:30\nevicted_keys:1")


def expiry(db):
    show(db, "SET pass A", "OK")
    show(db, "TTL pass", "(integer) -1")
    show(db, "EXPIRE pass 3", "(integer) 1")
    show(db, "TTL pass", ("(integer) 3", "(integer) 2", "(integer) 1", "(integer) 0"))
    show(db, "SET extend B", "OK")
    show(db, "EXPIRE extend 1", "(integer) 1")
    show(db, "EXPIRE extend 60", "(integer) 1")
    show(db, "SET edit C", "OK")
    show(db, "EXPIRE edit 1", "(integer) 1")
    show(db, "SET edit D", "OK")
    show(db, "TTL edit", "(integer) -1")
    print("    실제로 3.1초 기다립니다. 어떤 키가 남을까요?", flush=True)
    time.sleep(3.1)
    show(db, "GET pass", "(nil)")
    show(db, "TTL pass", "(integer) -2")
    show(db, "GET extend", '"B"')
    show(db, "GET edit", '"D"')
    show(db, "INFO memory", "used_memory:12\nmaxmemory:0\nevicted_keys:0")


def errors(db):
    show(db, "HELLO", "(error) ERR unknown command 'HELLO'")
    show(db, "GET", "(error) ERR wrong number of arguments for 'GET' command")
    show(db, "CONFIG SET maxmemory abc", "(error) ERR value is not an integer or out of range")
    show(db, "CONFIG SET maxmemory 4", "OK")
    show(db, "SET k 한", "OK")
    show(db, "SET k 한글", "(error) OOM command not allowed when used_memory > 'maxmemory'")
    show(db, "GET k", '"한"')
    show(db, "INFO memory", "used_memory:4\nmaxmemory:4\nevicted_keys:0")


def structures(db):
    table = db.data

    def trace():
        print(f"    키 {table.size()}개 / 버킷 {table.capacity}개"
              f"    a → {table.index('a')}번, i → {table.index('i')}번")

    for key in "ai":
        show(db, f"SET {key} {key.upper()}", "OK")
    trace()
    check((table.index("a"), table.index("i")), (1, 1))
    show(db, "DEL a", "(integer) 1")
    show(db, "GET i", '"I"')
    for key in "abcde":
        show(db, f"SET {key} {key.upper()}", "OK")
    trace()
    check(table.capacity, 8)
    show(db, "SET f F", "OK")
    trace()
    check((table.capacity, table.index("a"), table.index("i")), (16, 1, 9))
    show(db, "GET a", '"A"')
    show(db, "GET i", '"I"', True)
    show(db, "EXPIRE i 60", "(integer) 1")
    show(db, "EXPIRE a 30", "(integer) 1")
    print("    다음 만료 키  ", db.deadlines.peek()[1])
    check(db.deadlines.peek()[1], "a")
    show(db, "DEL a", "(integer) 1")
    print("    다음 만료 키  ", db.deadlines.peek()[1])
    check(db.deadlines.peek()[1], "i")


SCENES = (
    ("기본 명령 6개", "학생 이름을 저장했다가 지우고 목록까지 확인합니다.", basics),
    ("LRU 자동 제거", "첫 번째 키를 다시 읽으면 두 번째 키가 먼저 밀려납니다.", lru),
    ("메모리 회계", "같은 입력에서 조회를 빼고, 한글 한 글자의 크기도 확인합니다.", memory),
    ("TTL과 예약 변경", "만료, 연장, 덮어쓰기 세 경우를 한 번에 비교합니다.", expiry),
    ("오류 4종", "너무 큰 값으로 바꾸려 해도 원래 값은 남습니다.", errors),
    ("내부 구조 관찰 · 문항 6~14", "충돌, 버킷 확장, 사용 순서, 다음 만료 키를 살펴봅니다.", structures),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=int, nargs="?", choices=range(1, 7), help="장면 번호")
    parser.add_argument("--auto", action="store_true", help="장면 사이에 멈추지 않음")
    args = parser.parse_args()
    passed = 0
    for n, (title, line, play) in enumerate(SCENES, 1):
        if args.scene and args.scene != n:
            continue
        print(f"\n[{n}/6] {title}   ·   빈 저장소에서 시작\n{line}")
        if not args.auto and not args.scene:
            if input("Enter 실행  /  q 종료  > ").strip().lower() == "q":
                return
        try:
            play(Store())
        except RuntimeError as error:
            raise SystemExit(f"확인 필요 · 장면 {n} · {error}")
        passed += 1
        print("✓ 예상 결과와 일치")
    print(f"\n시연 완료 · {passed}개 장면 통과")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\n시연 종료")
