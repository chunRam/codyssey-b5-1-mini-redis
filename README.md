# B5-1 · Mini Redis

[Codyssey](https://github.com/chunRam/codyssey) / AI·SW 기초 / B5-1

**해시맵 · LRU · TTL**

## 미션 목표

문자열 키와 값을 메모리에 저장하고, 사용 이력과 만료 시간에 따라 항목을 정리하는 CLI를 만든다.

| 자료구조 | 역할 | 확인할 동작 |
| --- | --- | --- |
| 해시맵 | 키로 값 찾기 | 충돌한 키를 각각 조회하고 삭제한다. |
| 이중 연결 리스트 | 최근 사용 순서 유지 | 용량이 부족하면 가장 오래 사용하지 않은 항목을 제거한다. |
| 최소 힙 | 다음 만료 시간 찾기 | 만료 시간을 갱신한 키가 이전 시각에 삭제되지 않는지 확인한다. |

---

← [B4-2 리눅스 장애 분석](https://github.com/chunRam/codyssey-b4-2-troubleshooting)　·　[전체 미션](https://github.com/chunRam/codyssey)　·　[B5-2 Mini Git](https://github.com/chunRam/codyssey-b5-2-mini-git) →
