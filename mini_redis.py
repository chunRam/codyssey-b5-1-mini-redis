"""B5-1 대화형 명령 창. 입력 해석과 상태 변경을 분리한다."""
import re
from store import Store

NUMBER_ERROR = "(error) ERR value is not an integer or out of range"
SYNTAX_ERROR = "(error) ERR syntax error"
# 큰따옴표 안에서 따옴표와 역슬래시를 이스케이프할 수 있다.
TOKEN = re.compile(r'\s*(?:"((?:[^"\\]|\\.)*)"|([^\s"]+))(?=\s|$)')


def parse(line):
    """가장 긴 명령은 4단어다. 다섯 번째부터는 개수 오류로 처리한다."""
    line = line.strip()
    words = ()
    pos = 0
    while pos < len(line) and len(words) < 5:
        match = TOKEN.match(line, pos)
        if not match:
            raise ValueError(SYNTAX_ERROR)
        quoted, value = match.groups()
        if quoted is not None:
            value = re.sub(r'\\(["\\])', r'\1', quoted)
        words += (value,)
        pos = match.end()
    return words


def number(token):
    """부호가 있는 64비트 십진 정수만 받는다."""
    if not re.fullmatch(r"[+-]?[0-9]+", token):
        raise ValueError(NUMBER_ERROR)
    digits = token.lstrip("+-").lstrip("0") or "0"
    if len(digits) > 19:
        raise ValueError(NUMBER_ERROR)
    value = int(digits) * (-1 if token.startswith("-") else 1)
    if not -(2 ** 63) <= value < 2 ** 63:
        raise ValueError(NUMBER_ERROR)
    return value


def run_line(db, line):
    """한 줄을 실행하고, 종료 시 None을 반환한다. 시연과 CLI가 공유한다."""
    try:
        words = parse(line)
    except ValueError as error:
        return str(error)
    if not words:
        return ""
    name, args = words[0], words[1:]
    cmd = name.upper()
    if cmd in ("KEYS", "DBSIZE", "EXIT", "QUIT"):
        count = 0
    elif cmd in ("GET", "EXISTS", "DEL", "TTL", "INFO"):
        count = 1
    elif cmd in ("SET", "EXPIRE"):
        count = 2
    elif cmd == "CONFIG":
        count = 3
    else:
        return f"(error) ERR unknown command '{name}'"
    if len(args) != count:
        return f"(error) ERR wrong number of arguments for '{name}' command"
    if cmd in ("EXIT", "QUIT"):
        return None
    if cmd == "INFO" and args[0].lower() != "memory":
        return SYNTAX_ERROR
    try:
        if cmd == "CONFIG":
            if args[0].upper() != "SET" or args[1].lower() != "maxmemory":
                return SYNTAX_ERROR
            limit = number(args[2])
            if limit < 0:
                return NUMBER_ERROR
            args = (args[0], args[1], limit)
        elif cmd == "EXPIRE":
            args = (args[0], number(args[1]))
    except ValueError as error:
        return str(error)
    return db.execute(cmd, *args)


def main():
    """입력을 한 줄씩 받아 결과를 즉시 출력한다."""
    db = Store()
    while True:
        try:
            result = run_line(db, input("mini-redis> "))
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if result is None:
            break
        if result:
            print(result)


if __name__ == "__main__":
    main()
