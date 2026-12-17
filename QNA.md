# B5-1 · 6~17번 코드 설명 및 답변

[전체 목차](README.md)

<a name="q6"></a>

## 6. 이중 연결 리스트

**① 평가 질문**

이중 연결 리스트의 노드 구조(prev, next, data)와 핵심 메서드들이 O(1)로 동작하도록 어떻게 구성했는지 설명할 수 있는가?

**② 답변**

> 노드는 데이터와 앞뒤 이웃의 위치를 함께 기억합니다. A와 C 사이의 B를 빼려면 A의 다음을 C로, C의 이전을 A로 바꿉니다. 양 끝은 head와 tail로 바로 찾습니다. 노드 위치를 알고 있으면 항목 수와 관계없이 바꾸는 연결 수가 일정해서 O(1)입니다.

**③ 관련 코드 및 설명**

[linked_list.py 4~9행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/linked_list.py#L4-L9) — data는 데이터, prev는 앞 노드, next는 뒤 노드를 가리킵니다.

[linked_list.py 18~34행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/linked_list.py#L18-L34) — 새 노드를 앞이나 뒤에 연결하고 양 끝을 갱신합니다.

[linked_list.py 36~62행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/linked_list.py#L36-L62) — 양옆을 이어 노드를 빼고, 이동할 때는 같은 노드를 맨 앞에 다시 붙입니다.

<a name="q7"></a>

## 7. 해시 함수

**① 평가 질문**

해시맵에서 직접 설계한 해시 함수가 어떤 입력을 받아 어떤 과정을 거쳐 인덱스를 만드는지 설명할 수 있는가?

**② 답변**

> 키를 UTF-8 바이트로 바꿉니다. 0에서 시작해 이전 값에 31을 곱하고 이번 바이트를 더합니다. 마지막에 버킷 수로 나눈 나머지가 저장할 칸 번호입니다. 예를 들어 a는 97이므로 8칸일 때 1번 칸으로 갑니다.

**③ 관련 코드 및 설명**

[hash_map.py 16~21행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/hash_map.py#L16-L21) — 31을 곱해 글자 순서를 계산에 반영합니다. 매번 하위 32비트만 남기고 마지막에 칸 번호를 구합니다.

<a name="q8"></a>

## 8. 충돌 처리

**① 평가 질문**

충돌 해결을 체이닝 방식으로 어떻게 구현했는지(버킷 내부 구조 선택 포함) 설명할 수 있는가?

**② 답변**

> 서로 다른 키가 같은 칸으로 가는 현상이 충돌입니다. 예를 들어 8칸에서 a와 i는 모두 1번 칸으로 갑니다. 그 칸에 이중 연결 리스트를 두고 두 항목을 연결합니다. 조회하거나 지울 때는 실제 키를 비교하므로 a를 지워도 i가 남습니다.

**③ 관련 코드 및 설명**

[hash_map.py 24~39행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/hash_map.py#L24-L39) — 같은 버킷의 노드를 따라가며 키를 비교합니다. 새 키는 앞에 붙이고 같은 키는 값만 바꿉니다.

[hash_map.py 63~69행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/hash_map.py#L63-L69) — 키가 일치한 노드만 삭제합니다.

<a name="q9"></a>

## 9. 버킷 확장

**① 평가 질문**

로드 팩터 0.75 초과 시 "버킷 2배 확장"을 어떤 절차로 수행하는지 설명할 수 있는가?

**② 답변**

> 로드 팩터는 키 개수를 버킷 수로 나눈 값입니다. 8칸에 6개면 정확히 0.75라 유지합니다. 7번째 키를 넣으면 16칸짜리 배열을 만들고 기존 키의 칸 번호를 다시 계산합니다. 예를 들어 i는 105를 16으로 나눈 나머지인 9번 칸으로 옮겨집니다.

**③ 관련 코드 및 설명**

[hash_map.py 39~42행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/hash_map.py#L39-L42) — 새 키를 넣은 뒤 키 수의 4배가 버킷 수의 3배를 넘는지 확인합니다.

[hash_map.py 44~54행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/hash_map.py#L44-L54) — 두 배 크기의 배열에 기존 키와 값을 다시 배치합니다.

<a name="q10"></a>

## 10. LRU 자료구조

**① 평가 질문**

LRU 구현에서 "해시맵 + 이중 연결 리스트"가 각각 어떤 역할을 하고, 왜 둘 다 필요한지 설명할 수 있는가?

**② 답변**

> 해시맵은 지정한 키의 값과 그 키가 있는 노드를 찾습니다. 이중 연결 리스트는 최근 사용 순서를 관리합니다. 리스트만 쓰면 키를 찾느라 앞부터 살펴봐야 하고, 해시맵만 쓰면 어떤 키를 가장 오래 사용하지 않았는지 바로 알기 어렵습니다.

**③ 관련 코드 및 설명**

[store.py 12~20행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L12-L20) — 각 키의 Entry에 값과 사용 순서 노드의 위치를 보관합니다.

[store.py 56~58행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L56-L58) — 새 키를 리스트 맨 앞에 놓고 그 노드를 해시맵에서 찾을 수 있게 합니다.

[store.py 65~68행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L65-L68) — 리스트 맨 뒤에서 제거할 키를 고릅니다.

<a name="q11"></a>

## 11. LRU 시간 복잡도

**① 평가 질문**

O(1) LRU 달성 원리를 "조회(해시) + 갱신(리스트 이동)" 관점에서 설명할 수 있는가?

**② 답변**

> 해시로 키가 있는 칸을 찾고, 거기서 얻은 노드를 리스트 맨 앞으로 옮깁니다. 키 길이가 제한적이고 키가 고르게 분산되면 조회는 평균 O(1)입니다. 노드를 이미 알고 있으므로 이동은 O(1)입니다. 그래서 최근 사용 순서 갱신은 평균 O(1)입니다.

**③ 관련 코드 및 설명**

[hash_map.py 56~58행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/hash_map.py#L56-L58) — 해시로 고른 칸에서 키를 찾습니다. 충돌이 많으면 비교 횟수가 늘어납니다.

[store.py 90~95행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L90-L95) — 조회에 성공하면 저장해 둔 노드 위치를 넘깁니다.

[linked_list.py 58~62행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/linked_list.py#L58-L62) — 앞뒤 연결을 바꿔 해당 노드를 맨 앞으로 옮깁니다.

<a name="q12"></a>

## 12. 최소 힙

**① 평가 질문**

TTL 관리에 힙을 사용한 이유(가장 빠른 만료를 빠르게 찾는 성질)를 설명할 수 있는가?

**② 답변**

> 최소 힙은 만료 시각이 가장 이른 키를 맨 위에 둡니다. 예를 들어 30초 뒤와 60초 뒤에 만료될 키가 있으면 30초짜리 키부터 확인합니다. 그 키도 아직 유효하면 나머지 키도 모두 유효합니다. 맨 위를 확인하는 비용은 O(1)입니다.

**③ 관련 코드 및 설명**

[min_heap.py 22~23행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/min_heap.py#L22-L23) — 배열의 첫 칸에서 가장 이른 예약을 읽습니다.

[store.py 45~50행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L45-L50) — 맨 위가 만료됐으면 삭제한 뒤 다음 예약을 확인합니다.

[min_heap.py 63~80행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/min_heap.py#L63-L80) — 항목을 위나 아래로 옮겨 가장 이른 예약이 맨 위에 오도록 합니다.

<a name="q13"></a>

## 13. 메모리 초과

**① 평가 질문**

메모리 초과 시 eviction 흐름을 단계별로 설명할 수 있는가? (used_memory 산정/갱신, LRU 제거, evicted_keys 증가 포함)

**② 답변**

> 먼저 기한이 지난 키를 지웁니다. 새 키와 값의 UTF-8 바이트 수를 더하고, 한 항목만으로 한도를 넘으면 저장을 거절합니다. 저장할 때는 기존 크기를 빼고 새 크기를 더합니다. 합계가 한도를 넘는 동안 가장 오래 쓰지 않은 키부터 하나씩 지우고, 지울 때마다 사용량을 줄이고 제거 횟수를 올립니다.

**③ 관련 코드 및 설명**

[store.py 52~64행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L52-L64) — 한도 0은 무제한입니다. 덮어쓸 때는 기존 크기를 빼서 중복 계산을 막습니다.

[store.py 65~68행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L65-L68) — 한도 이내가 될 때까지 맨 뒤의 키를 지우고 evicted_keys를 올립니다.

[store.py 38~43행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L38-L43) — 지운 항목의 크기만큼 used_memory를 줄입니다. 직접 삭제와 시간 만료는 제거 횟수에 더하지 않습니다.

<a name="q14"></a>

## 14. GET 처리 순서

**① 평가 질문**

GET 명령어 전체 흐름을 순서대로 설명할 수 있는가? (TTL 확인 → 삭제 여부 → 값 반환 → LRU 갱신 조건)

**② 답변**

> GET을 실행하면 먼저 만료된 키를 정리합니다. 요청한 키를 해시맵에서 찾아 없으면 nil을 반환합니다. 있으면 돌려줄 값을 준비하고 해당 노드를 맨 앞으로 옮긴 뒤 값을 반환합니다. 성공한 조회만 최근 사용 순서를 바꿉니다.

**③ 관련 코드 및 설명**

[store.py 71~73행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L71-L73) — 명령을 시작할 때 만료된 키를 정리합니다.

[store.py 86~95행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L86-L95) — 87행에서 키를 찾습니다. 키가 없으면 92행에서 끝나고, 있을 때만 94행에서 사용 순서를 바꿉니다.

<a name="q15"></a>

## 15. LFU

**① 평가 질문**

"만약 LRU 대신 LFU 정책을 구현한다면 자료구조를 어떻게 변경해야 하는가?"에 합리적으로 답변할 수 있는가?

**② 답변**

> LRU는 마지막 사용 시점을 보고, LFU는 사용 횟수를 봅니다. 어제 A를 10번, 방금 B를 1번 읽었다면 LRU는 A를, LFU는 B를 먼저 지웁니다. LFU로 바꾼다면 키마다 횟수를 기록하고 같은 횟수끼리 리스트로 묶겠습니다. 가장 낮은 횟수의 그룹에서 가장 오래 쓰지 않은 키부터 지우겠습니다.

**③ 관련 코드 및 설명**

[store.py 12~20행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L12-L20) — 현재 Entry에 사용 횟수와 그룹 위치를 추가할 수 있습니다. 사용할 때마다 횟수가 하나 높은 그룹으로 옮깁니다.

[store.py 65~68행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L65-L68) — 현재는 전체 리스트의 꼬리를 고릅니다. LFU로 바꿀 때는 최소 횟수 그룹의 꼬리를 고르도록 이 부분을 바꿉니다.

<a name="q16"></a>

## 16. 10만 건

**① 평가 질문**

"데이터가 10만 건으로 늘어나면 현재 구조에서 병목이 될 수 있는 부분은 어디이며, 어떻게 개선할 수 있는가?"에 답변할 수 있는가?

**② 답변**

> 10만 건이 같은 시각에 만료되면 직후의 첫 명령이 10만 건을 정리하느라 늦어질 수 있습니다. 정리 작업을 나누되, 요청한 키의 만료 여부는 즉시 확인하겠습니다. 전체 개수나 사용량을 보여 줄 때는 남은 만료분도 반영해야 합니다. 전체 키 목록은 한 번에 일부씩 조회하도록 개선할 수 있습니다.

**③ 관련 코드 및 설명**

[store.py 45~50행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L45-L50) — 만료된 예약이 남아 있는 동안 한 명령에서 계속 삭제합니다.

[store.py 82~84행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L82-L84) — KEYS가 모든 키를 하나의 출력으로 만듭니다.

[scale.py 8~27행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/scale.py#L8-L27) — 10만 건의 기한을 같은 시각으로 설정합니다. 가상 시각 59초에는 10만 건, 60초와 61초에는 0건입니다. 세 시점의 처리 시간을 비교합니다.

<a name="q17"></a>

## 17. 메모리 산정

**① 평가 질문**

"used_memory에 자료구조 오버헤드까지 포함하는 모델로 바꾸면 무엇이 달라지고, 공정한 비교/채점을 위해 어떤 보정이 필요할지" 설명할 수 있는가?

**② 답변**

> 지금은 키와 값의 바이트 수만 셉니다. 노드, 포인터, 빈 버킷, 만료 예약까지 포함하면 같은 데이터를 넣어도 더 일찍 한도에 도달할 수 있습니다. 공정하게 비교하려면 빈 저장소의 기본 비용과 항목별 표준 크기를 정하고 같은 객체를 한 번만 세야 합니다. 실제 메모리를 측정할 때는 실행 환경과 측정 시점도 맞추겠습니다.

**③ 관련 코드 및 설명**

[store.py 52~55행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L52-L55) — 현재는 키와 값의 UTF-8 바이트 수만 더합니다.

[scale.py 28~31행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/scale.py#L28-L31) — 10만 건이 모두 만료되면 used_memory는 0이지만 버킷은 262,144개 남습니다. 저장한 값의 크기와 프로그램이 쓰는 실제 메모리가 다른 이유입니다.

[전체 목차](README.md)
