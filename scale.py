"""평가 문항 16. 가상 시계로 동시 만료를 만들고 실제 처리 시간은 별도로 잰다."""
from time import perf_counter

from mini_redis import run_line
from store import SECOND, Store


def main():
    now = 0
    db = Store(lambda: now)
    for i in range(100_000):
        run_line(db, f"SET k{i} v")
        run_line(db, f"EXPIRE k{i} 60")
    print("저장 직후 · 가상 시각 0초")
    print("키", db.data.size(), "/ 버킷", db.data.capacity, "/ 만료 예약", db.deadlines.size())
    print(run_line(db, "INFO memory"))
    if (db.data.size(), db.deadlines.size(), db.used_memory) != (100000, 100000, 688890):
        raise SystemExit("저장 결과 확인 필요")

    for second in (59, 60, 61):
        now = second * SECOND
        start = perf_counter()
        result = run_line(db, "DBSIZE")
        elapsed = (perf_counter() - start) * 1000
        print(f"가상 시각 {second}초  DBSIZE → {result}   실제 처리 {elapsed:.3f} ms")
        if result != ("(integer) 100000" if second == 59 else "(integer) 0"):
            raise SystemExit("만료 결과 확인 필요")
    print("정리 후 · 버킷", db.data.capacity, "/ 만료 예약", db.deadlines.size())
    print(run_line(db, "INFO memory"))
    if db.deadlines.size() or db.used_memory or db.evicted_keys or db.recent.head:
        raise SystemExit("정리 결과 확인 필요")


if __name__ == "__main__":
    main()
