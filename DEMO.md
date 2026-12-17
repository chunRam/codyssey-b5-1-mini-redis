# B5-1 · 1~5번 기능 시연

[전체 목차](README.md)

## 1. String 타입 기본 동작: SET, GET, DEL, EXISTS, DBSIZE, KEYS 명령어가 모두 정상 동작하는가?

<a name="q1-1"></a>

### 1-1. SET

**① 설명**

> SET은 키에 값을 저장하는 명령어입니다. student라는 키에 Alice라는 이름을 저장하겠습니다.

**② 입력**

```text
SET student Alice
```

**③ 결과**

```text
OK
```

OK는 저장에 성공했다는 뜻입니다.

**④ 관련 코드**

[store.py 56~64행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L56-L64) — 새 키를 등록하거나 기존 값을 바꾸고 사용량을 갱신합니다.

<a name="q1-2"></a>

### 1-2. GET

**① 설명**

> GET은 저장한 데이터를 조회하는 명령어입니다.

**② 입력**

```text
SET student Alice
GET student
```

**③ 결과**

```text
OK
"Alice"
```

저장한 이름이 정상적으로 조회되었습니다.

**④ 관련 코드**

[store.py 90~95행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L90-L95) — 데이터를 조회하고 최근 사용 순서를 갱신합니다.

<a name="q1-3"></a>

### 1-3. DEL

**① 설명**

> DEL은 지정한 키를 삭제합니다. 같은 키를 두 번 지워 보겠습니다.

**② 입력**

```text
SET student Alice
DEL student
DEL student
GET student
```

**③ 결과**

```text
OK
(integer) 1
(integer) 0
(nil)
```

처음에는 한 건을 삭제했고, 두 번째에는 지울 키가 없습니다. 다시 조회해도 값이 없습니다.

**④ 관련 코드**

[store.py 104~112행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L104-L112) — 키가 없으면 0을 반환하고, 있으면 삭제 후 1을 반환합니다.

[store.py 38~43행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L38-L43) — 만료 예약, 사용 순서, 저장된 값과 사용량을 함께 정리합니다.

<a name="q1-4"></a>

### 1-4. EXISTS

**① 설명**

> EXISTS는 키가 있는지 확인합니다. 삭제 전후를 비교하겠습니다.

**② 입력**

```text
SET student Alice
EXISTS student
DEL student
EXISTS student
```

**③ 결과**

```text
OK
(integer) 1
(integer) 1
(integer) 0
```

첫 번째 1은 키가 있다는 뜻이고, 두 번째 1은 삭제한 개수입니다. 마지막 0은 키가 없다는 뜻입니다.

**④ 관련 코드**

[store.py 96~97행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L96-L97) — 키가 있으면 1, 없으면 0을 반환합니다.

<a name="q1-5"></a>

### 1-5. DBSIZE

**① 설명**

> DBSIZE는 저장된 키의 개수를 알려 줍니다. 같은 키에 이름을 다시 저장해 보겠습니다.

**② 입력**

```text
SET student Alice
SET student Bob
DBSIZE
DEL student
DBSIZE
```

**③ 결과**

```text
OK
OK
(integer) 1
(integer) 1
(integer) 0
```

이름을 바꿔도 키는 student 하나입니다. 삭제하면 전체 개수는 0이 됩니다.

**④ 관련 코드**

[store.py 80~81행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L80-L81) — 해시맵에 저장된 키의 개수를 반환합니다.

<a name="q1-6"></a>

### 1-6. KEYS

**① 설명**

> KEYS는 저장된 키 이름을 보여 줍니다. 삭제하면 목록에서도 사라집니다.

**② 입력**

```text
SET student Alice
KEYS
DEL student
KEYS
```

**③ 결과**

```text
OK
1. "student"
(integer) 1
(empty array)
```

목록에는 키인 student가 표시됩니다. 삭제 후에는 목록이 비어 있습니다.

**④ 관련 코드**

[store.py 82~84행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L82-L84) — 키에 번호를 붙여 출력합니다. 키가 없으면 빈 목록을 표시합니다.

## 2. LRU 자동 제거: maxmemory 설정 후 제한 초과 시 가장 오래된 키가 자동 제거되는가?

<a name="q2-1"></a>

### 2-1. LRU 자동 제거

**① 설명**

> LRU는 가장 오래 사용하지 않은 키부터 지웁니다. 먼저 넣은 a를 다시 읽으면 어떤 키가 지워지는지 보겠습니다.

**② 입력**

빈 저장소에서 시작합니다. 앞 문항을 실행했다면 `exit`을 입력하고 터미널에서 `python3 mini_redis.py`를 다시 실행합니다.

```text
CONFIG SET maxmemory 4
SET a A
SET b B
GET a
SET c C
GET b
GET a
GET c
```

**③ 결과**

```text
OK
OK
OK
"A"
OK
(nil)
"A"
"C"
```

키와 값이 한 쌍에 2바이트라 4바이트에는 두 쌍만 들어갑니다. a를 다시 읽었으므로 c를 넣을 때 b가 지워집니다. `GET b`의 `(nil)`이 그 증거입니다.

**④ 관련 코드**

[store.py 90~95행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L90-L95) — 조회한 a를 최근 사용 순서의 맨 앞으로 옮깁니다.

[store.py 65~68행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L65-L68) — 한도를 넘으면 맨 뒤에 있는 b를 지우고 제거 횟수를 올립니다.

## 3. 메모리 정보 확인: INFO memory에서 used_memory/maxmemory/evicted_keys가 규칙에 맞게 출력되는가?

<a name="q3-1"></a>

### 3-1. INFO memory

**① 설명**

> INFO memory로 현재 사용량, 설정한 한도, 용량 때문에 지운 키의 수를 확인하겠습니다.

**② 입력**

빈 저장소에서 시작합니다. 앞 문항을 실행했다면 `exit`을 입력하고 터미널에서 `python3 mini_redis.py`를 다시 실행합니다.

```text
CONFIG SET maxmemory 4
SET k 한
INFO memory
SET a A
INFO memory
```

**③ 결과**

```text
OK
OK
used_memory:4
maxmemory:4
evicted_keys:0
OK
used_memory:2
maxmemory:4
evicted_keys:1
```

UTF-8에서 k는 1바이트, 한은 3바이트입니다. 4바이트를 채운 뒤 a와 A를 넣자 기존 키 k가 지워졌습니다. 사용량은 2바이트, 한도는 4바이트, 누적 제거 수는 1개입니다.

**④ 관련 코드**

[store.py 52~68행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L52-L68) — 키와 값의 바이트 수를 더하고 한도를 넘으면 오래된 키를 제거합니다.

[store.py 77~79행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L77-L79) — 사용량, 한도, 누적 제거 수를 출력합니다.

## 4. TTL 관리: EXPIRE/TTL 규칙이 동작하며 만료된 키가 적절히 제거되는가?

<a name="q4-1"></a>

### 4-1. EXPIRE와 TTL

**① 설명**

> EXPIRE는 기한을 설정하고 TTL은 남은 초를 알려 줍니다. 설정 전과 만료 후를 비교하겠습니다.

**② 입력**

빈 저장소에서 시작합니다. 앞 문항을 실행했다면 `exit`을 입력하고 터미널에서 `python3 mini_redis.py`를 다시 실행합니다.

```text
SET ticket A
TTL ticket
EXPIRE ticket 3
TTL ticket
```

**3초 이상 기다린 뒤** 같은 창에서 아래 두 줄을 입력합니다.

```text
GET ticket
TTL ticket
```

**③ 결과**

```text
OK
(integer) -1
(integer) 1
(integer) 2
(nil)
(integer) -2
```

기한이 없으면 -1입니다. 설정이 성공하면 1이 나옵니다. 다음 2는 남은 초의 예시로 입력 속도에 따라 달라집니다. 만료 후에는 값이 없고 TTL은 -2입니다.

**④ 관련 코드**

[store.py 98~112행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L98-L112) — 만료 시각을 예약하고 남은 초를 계산합니다.

[store.py 45~50행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L45-L50) — 기한이 지난 키를 다음 명령 전에 정리합니다.

<a name="q4-2"></a>

### 4-2. 만료 시간 초기화

**① 설명**

> 기한을 설정한 키에 새 값을 저장하면 기존 기한이 사라집니다.

**② 입력**

```text
SET ticket A
EXPIRE ticket 60
SET ticket B
TTL ticket
GET ticket
```

**③ 결과**

```text
OK
(integer) 1
OK
(integer) -1
"B"
```

새 값 B가 남아 있고 TTL이 -1이므로 기존 기한이 해제되었습니다.

**④ 관련 코드**

[store.py 59~64행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L59-L64) — 기존 만료 예약을 취소하고 새 값을 저장합니다.

## 5. 에러 처리: 잘못된 명령/인자/정수 오류/OOM이 표준 형식으로 출력되는가?

<a name="q5-1"></a>

### 5-1. 없는 명령

**① 설명**

> 등록되지 않은 명령을 입력해 보겠습니다.

**② 입력**

```text
HELLO
```

**③ 결과**

```text
(error) ERR unknown command 'HELLO'
```

HELLO를 알 수 없는 명령으로 표시하면 정상입니다.

**④ 관련 코드**

[mini_redis.py 49~60행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/mini_redis.py#L49-L60) — 지원하는 명령어인지 확인합니다.

<a name="q5-2"></a>

### 5-2. 인자 개수 오류

**① 설명**

> GET에 조회할 키를 빼고 입력하겠습니다.

**② 입력**

```text
GET
```

**③ 결과**

```text
(error) ERR wrong number of arguments for 'GET' command
```

GET에는 키 한 개가 필요하므로 인자 개수 오류가 표시됩니다.

**④ 관련 코드**

[mini_redis.py 53~62행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/mini_redis.py#L53-L62) — 필요한 인자 수와 실제 입력 개수를 비교합니다.

<a name="q5-3"></a>

### 5-3. 정수 오류

**① 설명**

> 메모리 한도를 숫자 대신 문자로 입력하겠습니다.

**② 입력**

```text
CONFIG SET maxmemory abc
```

**③ 결과**

```text
(error) ERR value is not an integer or out of range
```

abc는 정수가 아니므로 설정이 거절됩니다.

**④ 관련 코드**

[mini_redis.py 28~38행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/mini_redis.py#L28-L38) — 정수 형식과 허용 범위를 검사합니다.

<a name="q5-4"></a>

### 5-4. 메모리 초과

**① 설명**

> 한 항목의 크기가 한도보다 크면 저장이 거절됩니다. 이전 값이 남아 있는지도 확인하겠습니다.

**② 입력**

```text
CONFIG SET maxmemory 4
SET k 한
SET k 한글
GET k
```

**③ 결과**

```text
OK
OK
(error) OOM command not allowed when used_memory > 'maxmemory'
"한"
```

k와 한은 합쳐서 4바이트입니다. k와 한글은 7바이트라 저장할 수 없습니다. 마지막 조회에서 원래 값인 한이 나옵니다.

**④ 관련 코드**

[store.py 52~55행](https://github.com/chunRam/codyssey-b5-1-mini-redis/blob/main/store.py#L52-L55) — 기존 값을 바꾸기 전에 크기를 검사하고, 한도를 넘으면 OOM 오류를 반환합니다.

[전체 목차](README.md)
