import sys
import time
import random
import math
import hashlib
import base64

class HyperDimensionalHakbeom:
    def __init__(self):
        self.stack = []
        self.aux_stack = []
        self.heap = {}
        self.call_stack = []  # 함수 호출 시 복귀 주소 저장
        self.state = 0  # 0 ~ 63 (64상태)
        self.running = True
        self.pc = 0  # Program Counter
        self.saved_ip = 0  # 저장된 IP
        self.loop_count = 0  # 루프 카운터
        self.loop_start = -1  # 루프 시작 위치
        
        # 확장 자료구조 (상태 32-63용)
        self.strings = {}   # 문자열 저장소 {id: "string"}
        self.arrays = {}    # 배열 저장소 {id: [...]}
        self.queues = {}    # 큐 저장소 {id: deque}
        self.sets = {}      # 집합 저장소 {id: set()}
        self.maps = {}      # 맵 저장소 {id: {}}
        self.canvas = None  # 캔버스 (2D 배열)
        self.canvas_w = 80  # 캔버스 너비
        self.canvas_h = 24  # 캔버스 높이
        self.draw_color = ord('*')  # 그리기 문자
        self.cursor_x = 0
        self.cursor_y = 0
        self.next_id = 0    # 자료구조 ID 생성용

    def _pop(self):
        return self.stack.pop() if self.stack else 0

    def _push(self, val):
        self.stack.append(int(val))

    def run(self, source_code):
        # 0. 코드 형식 검증: 시작과 끝 확인
        START_MARKER = "학범아 밥 먹자~"
        END_MARKER = "학범아 그만 먹어!"
        
        stripped = source_code.strip()
        if not stripped.startswith(START_MARKER):
            print(f"❌ 에러: 코드는 '{START_MARKER}'로 시작해야 합니다!")
            print("   학범이가 배고파서 코드를 실행할 수 없습니다... 🍚")
            return
        
        if not stripped.endswith(END_MARKER):
            print(f"❌ 에러: 코드는 '{END_MARKER}'로 끝나야 합니다!")
            print("   학범이가 언제 그만 먹어야 할지 몰라요... 🍜")
            return
        
        # 마커 사이의 코드만 추출
        code_start = source_code.find(START_MARKER) + len(START_MARKER)
        code_end = source_code.rfind(END_MARKER)
        actual_code = source_code[code_start:code_end]
        
        # 1. 파싱 최적화: 유효 문자만 추출 (set으로 O(1) 검사)
        valid_chars = {'쿰', '척', '!', '?', '.', ','}
        tokens = [c for c in actual_code if c in valid_chars]
        
        if not tokens:
            return
        
        # 2. 로컬 변수 캐싱 (속성 접근 오버헤드 제거)
        pc = 0
        state = self.state
        running = True
        tokens_len = len(tokens)
        execute_cmd = self._execute_command
        
        # 3. 최적화된 메인 루프
        while pc < tokens_len and running:
            char = tokens[pc]
            
            if char == '쿰':
                state = (state + 1) & 63  # % 64 대신 비트 연산
            elif char == '척':
                state = (state - 1) & 63
            else:
                # 상태 동기화 후 명령 실행
                self.state = state
                new_pc = execute_cmd(char, pc, tokens)
                running = self.running
                state = self.state
                if new_pc is not None:
                    pc = new_pc
                    continue
            pc += 1
        
        # 최종 상태 저장
        self.state = state
        self.running = running

    def _execute_command(self, cmd, current_pc, tokens):
        """명령어 실행. 점프 시 새 PC 반환, 아니면 None 반환"""
        s = self.state
        
        # --- Group 0: System (0-3) ---
        if s == 0:
            if cmd == '?': self.running = False # EXIT
            elif cmd == '.': self.stack = []; self.state = 0 # RESET
            elif cmd == ',': print(f"[State: {self.state}]") # DUMP
        
        elif s == 1: # Constants Small
            if cmd == '!': self._push(0)
            elif cmd == '?': self._push(1)
            elif cmd == '.': self._push(2)
            elif cmd == ',': self._push(10)
            
        elif s == 2: # Constants Large
            if cmd == '!': self._push(32)
            elif cmd == '?': self._push(64)
            elif cmd == '.': self._push(100)
            elif cmd == ',': self._push(128)
            
        elif s == 3: # Unary
            if cmd == '!': self._push(self._pop() + 1)
            elif cmd == '?': self._push(self._pop() - 1)
            elif cmd == '.': self._push(abs(self._pop()))
            elif cmd == ',': self._push(-self._pop())

        # --- Group 1: Math (4-7) ---
        elif s == 4: # Basic Math
            b, a = self._pop(), self._pop()
            if cmd == '!': self._push(a + b)
            elif cmd == '?': self._push(a - b)
            elif cmd == '.': self._push(a * b)
            elif cmd == ',': self._push(a ** b)
            
        elif s == 5: # Div/Mod
            b, a = self._pop(), self._pop()
            if b == 0: b = 1 # Div by zero prevention
            if cmd == '!': self._push(a // b)
            elif cmd == '?': self._push(a % b)
            elif cmd == '.': self._push(max(a, b))
            elif cmd == ',': self._push(min(a, b))
        
        elif s == 6: # Advanced Math (SQRT, LOG, SIN, COS)
            a = self._pop()
            if cmd == '!':  # SQRT (제곱근)
                self._push(int(math.sqrt(abs(a))))
            elif cmd == '?':  # LOG (자연로그, ln)
                if a > 0:
                    self._push(int(math.log(a)))
                else:
                    self._push(0)
            elif cmd == '.':  # SIN (사인, 라디안 입력, 결과 *100 정수화)
                self._push(int(math.sin(a) * 100))
            elif cmd == ',':  # COS (코사인, 라디안 입력, 결과 *100 정수화)
                self._push(int(math.cos(a) * 100))
        
        elif s == 7: # Reserved (예약됨 - 확장용)
            pass  # NOP

        # --- Group 2: Memory (8-11) ---
        elif s == 8: # Stack Ops
            if cmd == '!': # DUP
                if self.stack: self.stack.append(self.stack[-1])
            elif cmd == '?': # DROP
                self._pop()
            elif cmd == '.': # SWAP
                if len(self.stack) >= 2:
                    self.stack[-1], self.stack[-2] = self.stack[-2], self.stack[-1]
            elif cmd == ',': # OVER (3번째 값 복사)
                if len(self.stack) >= 2:
                    self._push(self.stack[-2])
        
        elif s == 9: # Stack Ops Advanced
            if cmd == '!': # ROT (회전: a b c -> b c a)
                if len(self.stack) >= 3:
                    self.stack[-3], self.stack[-2], self.stack[-1] = \
                        self.stack[-2], self.stack[-1], self.stack[-3]
            elif cmd == '?': # DEPTH (스택 크기)
                self._push(len(self.stack))
            elif cmd == '.': # CLEAR (스택 비움)
                self.stack = []
            elif cmd == ',': # PICK (n번째 복사)
                n = self._pop()
                if 0 <= n < len(self.stack):
                    self._push(self.stack[-(n+1)])
        
        elif s == 10: # Dual Stack Ops
            if cmd == '!': # Mv > (메인 -> 보조 스택)
                if self.stack:
                    self.aux_stack.append(self.stack.pop())
            elif cmd == '?': # Mv < (보조 -> 메인 스택)
                if self.aux_stack:
                    self.stack.append(self.aux_stack.pop())
            elif cmd == '.': # SwapStack (스택 교환)
                self.stack, self.aux_stack = self.aux_stack, self.stack
            elif cmd == ',': # CopyStack (보조스택 맨위를 메인에 복사)
                if self.aux_stack:
                    self._push(self.aux_stack[-1])
        
        elif s == 11: # Reserved
            pass
        
        # --- Group 3: Heap (12-15) ---
        elif s == 12: 
            if cmd == '!': # STORE (addr, val)
                val = self._pop()
                addr = self._pop()
                self.heap[addr] = val
            elif cmd == '?': # LOAD (addr)
                addr = self._pop()
                self._push(self.heap.get(addr, 0))
            elif cmd == '.': # MALLOC (할당 - 사용가능한 주소 반환)
                size = self._pop()
                # 간단히 가장 큰 사용중인 주소 + 1 반환
                if self.heap:
                    new_addr = max(self.heap.keys()) + 1
                else:
                    new_addr = 0
                self._push(new_addr)
            elif cmd == ',': # FREE (해제)
                addr = self._pop()
                if addr in self.heap:
                    del self.heap[addr]

        elif s == 13: # String Ops
            if cmd == '!': # STR_PUT (시작주소, 문자열길이, 값들...)
                length = self._pop()
                start_addr = self._pop()
                for i in range(length):
                    self.heap[start_addr + i] = self._pop()
            elif cmd == '?': # STR_GET (시작주소, 길이 -> 값들 푸시)
                length = self._pop()
                start_addr = self._pop()
                for i in range(length):
                    self._push(self.heap.get(start_addr + i, 0))
            elif cmd == '.': # MEMCPY (src, dst, len)
                length = self._pop()
                dst = self._pop()
                src = self._pop()
                for i in range(length):
                    self.heap[dst + i] = self.heap.get(src + i, 0)
            elif cmd == ',': # MEMSET (addr, val, len)
                length = self._pop()
                val = self._pop()
                addr = self._pop()
                for i in range(length):
                    self.heap[addr + i] = val

        elif s == 14: # Pointer Ops
            if cmd == '!': # PUSH_PTR (현재 힙 포인터)
                self._push(len(self.heap))
            elif cmd == '?': # INC_PTR (스택 맨위 주소 +1)
                self._push(self._pop() + 1)
            elif cmd == '.': # DEC_PTR (스택 맨위 주소 -1)
                self._push(self._pop() - 1)
            elif cmd == ',': # DEREF (*ptr - 주소의 값 로드)
                addr = self._pop()
                self._push(self.heap.get(addr, 0))
        
        elif s == 15: # Reserved
            pass

        # --- Group 4: Logic (16-19) ---
        elif s == 16: # Bitwise
            b, a = self._pop(), self._pop()
            if cmd == '!': self._push(a & b)
            elif cmd == '?': self._push(a | b)
            elif cmd == '.': self._push(a ^ b)
            elif cmd == ',': self._push(~a & 0xFFFFFFFF)  # NOT (32비트)
        
        elif s == 17: # Shift & NAND/NOR
            b, a = self._pop(), self._pop()
            if cmd == '!': self._push(a << b)  # LSHIFT
            elif cmd == '?': self._push(a >> b)  # RSHIFT
            elif cmd == '.': self._push(~(a & b) & 0xFFFFFFFF)  # NAND
            elif cmd == ',': self._push(~(a | b) & 0xFFFFFFFF)  # NOR
        
        elif s == 18: # Boolean Tests
            a = self._pop()
            if cmd == '!': self._push(1 if a != 0 else 0)  # BOOL
            elif cmd == '?': self._push(1 if a == 0 else 0)  # IS_ZERO
            elif cmd == '.': self._push(1 if a < 0 else 0)  # IS_NEG
            elif cmd == ',': self._push(1 if a > 0 else 0)  # IS_POS
        
        elif s == 19: # Reserved
            pass
            
        # --- Group 5: Compare (20-23) ---
        elif s == 20: 
            b, a = self._pop(), self._pop()
            if cmd == '!': self._push(1 if a == b else 0)
            elif cmd == '?': self._push(1 if a != b else 0)
            elif cmd == '.': self._push(1 if a > b else 0)
            elif cmd == ',': self._push(1 if a < b else 0)
        
        elif s == 21: # Compare Extended
            b, a = self._pop(), self._pop()
            if cmd == '!': self._push(1 if a >= b else 0)  # GTE
            elif cmd == '?': self._push(1 if a <= b else 0)  # LTE
            elif cmd == '.': self._push(1 if a % 2 == 0 else 0)  # IS_EVEN
            elif cmd == ',': self._push(1 if a % 2 == 1 else 0)  # IS_ODD
        
        elif s == 22: # CMP
            if cmd == '!':
                b, a = self._pop(), self._pop()
                if a < b: self._push(-1)
                elif a > b: self._push(1)
                else: self._push(0)
        
        elif s == 23: # Reserved
            pass

        # --- Group 6: Flow (24-27) - PC 조작 가능! ---
        elif s == 24: # Jump
            if cmd == '!':  # JMP (절대 점프)
                target = self._pop()
                return target  # 새 PC 반환
            elif cmd == '?':  # REL_JMP (상대 점프)
                offset = self._pop()
                return current_pc + offset
            elif cmd == '.':  # SKIP (1칸 건너뜀)
                return current_pc + 1
            elif cmd == ',':  # LOOP (n회 반복 시작)
                n = self._pop()
                if n > 0:
                    self.loop_count = n
                    self.loop_start = current_pc + 1
        
        elif s == 25: # Conditional Jump
            condition = self._pop()
            target = self._pop()
            if cmd == '!':  # JZ (0이면 점프)
                if condition == 0:
                    return target
            elif cmd == '?':  # JNZ (0 아니면 점프)
                if condition != 0:
                    return target
            elif cmd == '.':  # JG (> 0 점프)
                if condition > 0:
                    return target
            elif cmd == ',':  # JL (< 0 점프)
                if condition < 0:
                    return target
        
        elif s == 26: # Function Control
            if cmd == '!':  # CALL (함수 호출)
                target = self._pop()
                self.call_stack.append(current_pc + 1)  # 복귀 주소 저장
                return target
            elif cmd == '?':  # RET (복귀)
                if self.call_stack:
                    return self.call_stack.pop()
            elif cmd == '.':  # SAVE_IP (현재 위치 저장)
                self.saved_ip = current_pc
            elif cmd == ',':  # LOAD_IP (저장된 위치로 점프)
                return self.saved_ip

        elif s == 27: # Util
            if cmd == '!':  # SLEEP (밀리초 대기)
                ms = self._pop()
                time.sleep(ms / 1000)
            elif cmd == '?':  # TIME (현재 시간 타임스탬프)
                self._push(int(time.time()))
            elif cmd == '.':  # RAND (0~스택값 사이 난수)
                max_val = self._pop()
                if max_val <= 0: max_val = 100
                self._push(random.randint(0, max_val))
            elif cmd == ',':  # SEED (난수 시드 설정)
                seed = self._pop()
                random.seed(seed)

        # --- Group 7: I/O (28-31) ---
        elif s == 28:
            if cmd == '!': print(self._pop(), end=' ') # Print Num
            elif cmd == '?': print(chr(self._pop() % 128), end='') # Print Char (ASCII)
            elif cmd == '.': # P_STR (문자열 출력 - 0까지)
                addr = self._pop()
                while self.heap.get(addr, 0) != 0:
                    print(chr(self.heap[addr] % 128), end='')
                    addr += 1
            elif cmd == ',': print() # Newline

        elif s == 29:
            if cmd == '!': # Input Num
                try: self._push(int(input()))
                except: self._push(0)
            elif cmd == '?': # Input Char
                try: self._push(ord(input()[0]))
                except: self._push(0)
            elif cmd == '.': # IN_STR (문자열 입력 -> 힙)
                addr = self._pop()
                s_input = input()
                for i, c in enumerate(s_input):
                    self.heap[addr + i] = ord(c)
                self.heap[addr + len(s_input)] = 0  # null terminator
            elif cmd == ',': # FLUSH
                sys.stdout.flush()
        
        elif s == 30: # File I/O (간이 구현)
            if cmd == '!': # FILE_OPEN (파일명 주소 -> 파일핸들)
                # 간이 구현: 파일핸들 = 주소값 자체
                addr = self._pop()
                self._push(addr)  # 핸들로 주소 반환
            elif cmd == '?': # FILE_READ (핸들 -> 내용을 힙에)
                pass  # 실제 파일 I/O는 보안상 생략
            elif cmd == '.': # FILE_WRITE
                pass
            elif cmd == ',': # FILE_CLOSE
                self._pop()  # 핸들 버림

        elif s == 31: # Debug
            if cmd == '!': print(f"STACK: {self.stack}")
            elif cmd == '?': print(f"HEAP: {self.heap}")
            elif cmd == '.': print(f"STATE: {self.state}, PC: {current_pc}, CALL_STACK: {self.call_stack}")
            elif cmd == ',':  # PANIC
                print(f"PANIC! State={self.state}, Stack={self.stack}")
                self.running = False

        # =========================================================
        # === 확장 상태 32-63: 고급 기능 ===
        # =========================================================

        # --- Group 8: String (32-35) ---
        elif s == 32:  # String Basic
            if cmd == '!':  # STR_LEN (문자열ID -> 길이)
                sid = self._pop()
                self._push(len(self.strings.get(sid, "")))
            elif cmd == '?':  # STR_CAT (id1, id2 -> new_id)
                id2, id1 = self._pop(), self._pop()
                s1 = self.strings.get(id1, "")
                s2 = self.strings.get(id2, "")
                new_id = self._new_id()
                self.strings[new_id] = s1 + s2
                self._push(new_id)
            elif cmd == '.':  # STR_CMP (id1, id2 -> -1/0/1)
                id2, id1 = self._pop(), self._pop()
                s1 = self.strings.get(id1, "")
                s2 = self.strings.get(id2, "")
                if s1 < s2: self._push(-1)
                elif s1 > s2: self._push(1)
                else: self._push(0)
            elif cmd == ',':  # STR_NEW (힙주소, 길이 -> 문자열ID)
                length = self._pop()
                addr = self._pop()
                chars = [chr(self.heap.get(addr + i, 0) % 128) for i in range(length)]
                new_id = self._new_id()
                self.strings[new_id] = "".join(chars)
                self._push(new_id)

        elif s == 33:  # String Char
            if cmd == '!':  # CHAR_AT (id, index -> char_code)
                idx = self._pop()
                sid = self._pop()
                s = self.strings.get(sid, "")
                if 0 <= idx < len(s):
                    self._push(ord(s[idx]))
                else:
                    self._push(0)
            elif cmd == '?':  # STR_FIND (haystack_id, needle_id -> index)
                needle_id = self._pop()
                haystack_id = self._pop()
                haystack = self.strings.get(haystack_id, "")
                needle = self.strings.get(needle_id, "")
                self._push(haystack.find(needle))
            elif cmd == '.':  # STR_UPPER (id -> new_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                new_id = self._new_id()
                self.strings[new_id] = s.upper()
                self._push(new_id)
            elif cmd == ',':  # STR_LOWER (id -> new_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                new_id = self._new_id()
                self.strings[new_id] = s.lower()
                self._push(new_id)

        elif s == 34:  # String Transform
            if cmd == '!':  # STR_REV (id -> new_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                new_id = self._new_id()
                self.strings[new_id] = s[::-1]
                self._push(new_id)
            elif cmd == '?':  # STR_TRIM (id -> new_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                new_id = self._new_id()
                self.strings[new_id] = s.strip()
                self._push(new_id)
            elif cmd == '.':  # STR_SUB (id, start, end -> new_id)
                end = self._pop()
                start = self._pop()
                sid = self._pop()
                s = self.strings.get(sid, "")
                new_id = self._new_id()
                self.strings[new_id] = s[start:end]
                self._push(new_id)
            elif cmd == ',':  # STR_PRINT (id) 문자열 출력
                sid = self._pop()
                print(self.strings.get(sid, ""), end="")

        elif s == 35:  # String Convert
            if cmd == '!':  # NUM_TO_STR (num -> str_id)
                num = self._pop()
                new_id = self._new_id()
                self.strings[new_id] = str(num)
                self._push(new_id)
            elif cmd == '?':  # STR_TO_NUM (str_id -> num)
                sid = self._pop()
                s = self.strings.get(sid, "0")
                try:
                    self._push(int(s))
                except:
                    self._push(0)
            elif cmd == '.':  # CHR (code -> str_id)
                code = self._pop()
                new_id = self._new_id()
                self.strings[new_id] = chr(code % 0x10FFFF)
                self._push(new_id)
            elif cmd == ',':  # ORD (str_id -> first char code)
                sid = self._pop()
                s = self.strings.get(sid, "")
                self._push(ord(s[0]) if s else 0)

        # --- Group 9: Array (36-39) ---
        elif s == 36:  # Array Basic
            if cmd == '!':  # ARR_NEW (size -> arr_id)
                size = self._pop()
                new_id = self._new_id()
                self.arrays[new_id] = [0] * size
                self._push(new_id)
            elif cmd == '?':  # ARR_LEN (arr_id -> length)
                aid = self._pop()
                self._push(len(self.arrays.get(aid, [])))
            elif cmd == '.':  # ARR_GET (arr_id, index -> value)
                idx = self._pop()
                aid = self._pop()
                arr = self.arrays.get(aid, [])
                if 0 <= idx < len(arr):
                    self._push(arr[idx])
                else:
                    self._push(0)
            elif cmd == ',':  # ARR_SET (arr_id, index, value)
                val = self._pop()
                idx = self._pop()
                aid = self._pop()
                if aid in self.arrays and 0 <= idx < len(self.arrays[aid]):
                    self.arrays[aid][idx] = val

        elif s == 37:  # Array Stack-like
            if cmd == '!':  # ARR_PUSH (arr_id, value)
                val = self._pop()
                aid = self._pop()
                if aid in self.arrays:
                    self.arrays[aid].append(val)
            elif cmd == '?':  # ARR_POP (arr_id -> value)
                aid = self._pop()
                if aid in self.arrays and self.arrays[aid]:
                    self._push(self.arrays[aid].pop())
                else:
                    self._push(0)
            elif cmd == '.':  # ARR_SHIFT (arr_id -> value, 앞에서 제거)
                aid = self._pop()
                if aid in self.arrays and self.arrays[aid]:
                    self._push(self.arrays[aid].pop(0))
                else:
                    self._push(0)
            elif cmd == ',':  # ARR_UNSHIFT (arr_id, value, 앞에 추가)
                val = self._pop()
                aid = self._pop()
                if aid in self.arrays:
                    self.arrays[aid].insert(0, val)

        elif s == 38:  # Array Transform
            if cmd == '!':  # ARR_SLICE (arr_id, start, end -> new_id)
                end = self._pop()
                start = self._pop()
                aid = self._pop()
                arr = self.arrays.get(aid, [])
                new_id = self._new_id()
                self.arrays[new_id] = arr[start:end]
                self._push(new_id)
            elif cmd == '?':  # ARR_CONCAT (id1, id2 -> new_id)
                id2 = self._pop()
                id1 = self._pop()
                arr1 = self.arrays.get(id1, [])
                arr2 = self.arrays.get(id2, [])
                new_id = self._new_id()
                self.arrays[new_id] = arr1 + arr2
                self._push(new_id)
            elif cmd == '.':  # ARR_REV (arr_id -> new_id)
                aid = self._pop()
                arr = self.arrays.get(aid, [])
                new_id = self._new_id()
                self.arrays[new_id] = arr[::-1]
                self._push(new_id)
            elif cmd == ',':  # ARR_SORT (arr_id) in-place
                aid = self._pop()
                if aid in self.arrays:
                    self.arrays[aid].sort()

        elif s == 39:  # Array Search
            if cmd == '!':  # ARR_FIND (arr_id, value -> index)
                val = self._pop()
                aid = self._pop()
                arr = self.arrays.get(aid, [])
                self._push(arr.index(val) if val in arr else -1)
            elif cmd == '?':  # ARR_COUNT (arr_id, value -> count)
                val = self._pop()
                aid = self._pop()
                arr = self.arrays.get(aid, [])
                self._push(arr.count(val))
            elif cmd == '.':  # ARR_FILL (arr_id, value)
                val = self._pop()
                aid = self._pop()
                if aid in self.arrays:
                    self.arrays[aid] = [val] * len(self.arrays[aid])
            elif cmd == ',':  # ARR_CLEAR (arr_id)
                aid = self._pop()
                if aid in self.arrays:
                    self.arrays[aid] = []

        # --- Group 10: AdvMath (40-43) ---
        elif s == 40:  # Rounding
            a = self._pop()
            if cmd == '!': self._push(int(math.floor(a)))  # FLOOR
            elif cmd == '?': self._push(int(math.ceil(a)))  # CEIL
            elif cmd == '.': self._push(int(round(a)))  # ROUND
            elif cmd == ',': self._push(int(math.trunc(a)))  # TRUNC

        elif s == 41:  # Constants (×1000 정수화)
            if cmd == '!': self._push(3141)  # PI (×1000)
            elif cmd == '?': self._push(2718)  # E (×1000)
            elif cmd == ',': self._push(6283)  # TAU (×1000)
            elif cmd == '.': self._push(1618)  # PHI (×1000)

        elif s == 42:  # Trig Inverse (×100 정수화)
            a = self._pop() / 100  # 입력값 /100
            if cmd == '!': self._push(int(math.atan(a) * 100))  # ATAN
            elif cmd == '?': 
                a = max(-1, min(1, a))
                self._push(int(math.asin(a) * 100))  # ASIN
            elif cmd == '.':
                a = max(-1, min(1, a))
                self._push(int(math.acos(a) * 100))  # ACOS
            elif cmd == ',': self._push(int(math.tan(a) * 100))  # TAN

        elif s == 43:  # Advanced Calc
            if cmd == '!':  # HYPOT (a, b -> sqrt(a²+b²))
                b, a = self._pop(), self._pop()
                self._push(int(math.hypot(a, b)))
            elif cmd == '?':  # DEG2RAD (deg -> rad×100)
                deg = self._pop()
                self._push(int(math.radians(deg) * 100))
            elif cmd == '.':  # RAD2DEG (rad×100 -> deg)
                rad = self._pop() / 100
                self._push(int(math.degrees(rad)))
            elif cmd == ',':  # FACTORIAL (n -> n!)
                n = self._pop()
                if 0 <= n <= 20:
                    self._push(math.factorial(n))
                else:
                    self._push(0)

        # --- Group 11: DataStruct (44-47) ---
        elif s == 44:  # Queue
            if cmd == '!':  # QUEUE_NEW -> queue_id
                new_id = self._new_id()
                self.queues[new_id] = []
                self._push(new_id)
            elif cmd == '?':  # QUEUE_PUSH (id, value)
                val = self._pop()
                qid = self._pop()
                if qid in self.queues:
                    self.queues[qid].append(val)
            elif cmd == '.':  # QUEUE_POP (id -> value)
                qid = self._pop()
                if qid in self.queues and self.queues[qid]:
                    self._push(self.queues[qid].pop(0))
                else:
                    self._push(0)
            elif cmd == ',':  # QUEUE_PEEK (id -> value)
                qid = self._pop()
                if qid in self.queues and self.queues[qid]:
                    self._push(self.queues[qid][0])
                else:
                    self._push(0)

        elif s == 45:  # Set
            if cmd == '!':  # SET_NEW -> set_id
                new_id = self._new_id()
                self.sets[new_id] = set()
                self._push(new_id)
            elif cmd == '?':  # SET_ADD (id, value)
                val = self._pop()
                sid = self._pop()
                if sid in self.sets:
                    self.sets[sid].add(val)
            elif cmd == '.':  # SET_DEL (id, value)
                val = self._pop()
                sid = self._pop()
                if sid in self.sets:
                    self.sets[sid].discard(val)
            elif cmd == ',':  # SET_HAS (id, value -> 0/1)
                val = self._pop()
                sid = self._pop()
                self._push(1 if val in self.sets.get(sid, set()) else 0)

        elif s == 46:  # Map
            if cmd == '!':  # MAP_NEW -> map_id
                new_id = self._new_id()
                self.maps[new_id] = {}
                self._push(new_id)
            elif cmd == '?':  # MAP_SET (id, key, value)
                val = self._pop()
                key = self._pop()
                mid = self._pop()
                if mid in self.maps:
                    self.maps[mid][key] = val
            elif cmd == '.':  # MAP_GET (id, key -> value)
                key = self._pop()
                mid = self._pop()
                self._push(self.maps.get(mid, {}).get(key, 0))
            elif cmd == ',':  # MAP_DEL (id, key)
                key = self._pop()
                mid = self._pop()
                if mid in self.maps and key in self.maps[mid]:
                    del self.maps[mid][key]

        elif s == 47:  # Struct (맵 래핑)
            if cmd == '!':  # STRUCT_LEN (id -> field count)
                sid = self._pop()
                self._push(len(self.maps.get(sid, {})))
            elif cmd == '?':  # STRUCT_KEYS (id -> 스택에 키들 푸시)
                sid = self._pop()
                for key in self.maps.get(sid, {}).keys():
                    self._push(key)
            elif cmd == '.':  # STRUCT_VALS (id -> 스택에 값들 푸시)
                sid = self._pop()
                for val in self.maps.get(sid, {}).values():
                    self._push(val)
            elif cmd == ',':  # STRUCT_CLEAR (id)
                sid = self._pop()
                if sid in self.maps:
                    self.maps[sid] = {}

        # --- Group 12: Canvas (48-51) ---
        elif s == 48:  # Canvas Setup
            if cmd == '!':  # CANVAS_NEW (w, h)
                h, w = self._pop(), self._pop()
                self.canvas_w = max(1, min(200, w))
                self.canvas_h = max(1, min(50, h))
                self.canvas = [[ord(' ')] * self.canvas_w for _ in range(self.canvas_h)]
            elif cmd == '?':  # CANVAS_CLEAR
                if self.canvas:
                    self.canvas = [[ord(' ')] * self.canvas_w for _ in range(self.canvas_h)]
            elif cmd == '.':  # SET_COLOR (char_code)
                self.draw_color = self._pop() % 128
            elif cmd == ',':  # SET_POS (x, y)
                self.cursor_y = self._pop()
                self.cursor_x = self._pop()

        elif s == 49:  # Draw Primitives
            if cmd == '!':  # DRAW_PIXEL (x, y)
                y, x = self._pop(), self._pop()
                if self.canvas and 0 <= x < self.canvas_w and 0 <= y < self.canvas_h:
                    self.canvas[y][x] = self.draw_color
            elif cmd == '?':  # DRAW_LINE (x1, y1, x2, y2) - Bresenham
                y2, x2, y1, x1 = self._pop(), self._pop(), self._pop(), self._pop()
                if self.canvas:
                    dx, dy = abs(x2-x1), abs(y2-y1)
                    sx = 1 if x1 < x2 else -1
                    sy = 1 if y1 < y2 else -1
                    err = dx - dy
                    while True:
                        if 0 <= x1 < self.canvas_w and 0 <= y1 < self.canvas_h:
                            self.canvas[y1][x1] = self.draw_color
                        if x1 == x2 and y1 == y2: break
                        e2 = 2 * err
                        if e2 > -dy: err -= dy; x1 += sx
                        if e2 < dx: err += dx; y1 += sy
            elif cmd == '.':  # DRAW_RECT (x, y, w, h) 테두리만
                h, w, y, x = self._pop(), self._pop(), self._pop(), self._pop()
                if self.canvas:
                    for i in range(w):
                        if 0 <= x+i < self.canvas_w:
                            if 0 <= y < self.canvas_h: self.canvas[y][x+i] = self.draw_color
                            if 0 <= y+h-1 < self.canvas_h: self.canvas[y+h-1][x+i] = self.draw_color
                    for j in range(h):
                        if 0 <= y+j < self.canvas_h:
                            if 0 <= x < self.canvas_w: self.canvas[y+j][x] = self.draw_color
                            if 0 <= x+w-1 < self.canvas_w: self.canvas[y+j][x+w-1] = self.draw_color
            elif cmd == ',':  # DRAW_CIRCLE (cx, cy, r) - Midpoint
                r, cy, cx = self._pop(), self._pop(), self._pop()
                if self.canvas and r > 0:
                    x, y, d = r, 0, 1 - r
                    while x >= y:
                        for px, py in [(cx+x,cy+y),(cx-x,cy+y),(cx+x,cy-y),(cx-x,cy-y),
                                       (cx+y,cy+x),(cx-y,cy+x),(cx+y,cy-x),(cx-y,cy-x)]:
                            if 0 <= px < self.canvas_w and 0 <= py < self.canvas_h:
                                self.canvas[py][px] = self.draw_color
                        y += 1
                        if d <= 0: d += 2*y + 1
                        else: x -= 1; d += 2*(y-x) + 1

        elif s == 50:  # Draw Text/Fill
            if cmd == '!':  # DRAW_TEXT (x, y, str_id)
                sid = self._pop()
                y, x = self._pop(), self._pop()
                s = self.strings.get(sid, "")
                if self.canvas:
                    for i, c in enumerate(s):
                        if 0 <= x+i < self.canvas_w and 0 <= y < self.canvas_h:
                            self.canvas[y][x+i] = ord(c)
            elif cmd == '?':  # FILL_RECT (x, y, w, h)
                h, w, y, x = self._pop(), self._pop(), self._pop(), self._pop()
                if self.canvas:
                    for j in range(h):
                        for i in range(w):
                            if 0 <= x+i < self.canvas_w and 0 <= y+j < self.canvas_h:
                                self.canvas[y+j][x+i] = self.draw_color
            elif cmd == '.':  # PUT_CHAR (x, y, char_code)
                ch = self._pop()
                y, x = self._pop(), self._pop()
                if self.canvas and 0 <= x < self.canvas_w and 0 <= y < self.canvas_h:
                    self.canvas[y][x] = ch % 128
            elif cmd == ',':  # GET_CHAR (x, y -> char_code)
                y, x = self._pop(), self._pop()
                if self.canvas and 0 <= x < self.canvas_w and 0 <= y < self.canvas_h:
                    self._push(self.canvas[y][x])
                else:
                    self._push(0)

        elif s == 51:  # Canvas I/O
            if cmd == '!':  # GET_PIXEL (x, y -> char)
                y, x = self._pop(), self._pop()
                if self.canvas and 0 <= x < self.canvas_w and 0 <= y < self.canvas_h:
                    self._push(self.canvas[y][x])
                else:
                    self._push(0)
            elif cmd == '?':  # RENDER (캔버스 출력)
                if self.canvas:
                    for row in self.canvas:
                        print("".join(chr(c) for c in row))
            elif cmd == '.':  # CANVAS_W -> width
                self._push(self.canvas_w)
            elif cmd == ',':  # CANVAS_H -> height
                self._push(self.canvas_h)

        # --- Group 13: Audio (52-55) - 심플 비프 ---
        elif s == 52:  # Beep
            if cmd == '!':  # BEEP (간단한 비프)
                print('\a', end='')  # 터미널 벨
            elif cmd == '?':  # TONE (freq, duration) - 시뮬레이션
                duration = self._pop()
                freq = self._pop()
                print(f"[TONE {freq}Hz {duration}ms]", end='')
            elif cmd == '.':  # NOTE (음계 0-11, 옥타브) 
                octave = self._pop()
                note = self._pop() % 12
                notes = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
                print(f"[{notes[note]}{octave}]", end='')
            elif cmd == ',':  # SILENCE
                pass

        elif s == 53:  # Playback (시뮬레이션)
            if cmd == '!': print("[PLAY]", end='')
            elif cmd == '?': print("[PAUSE]", end='')
            elif cmd == '.': print("[STOP]", end='')
            elif cmd == ',': print("[LOOP]", end='')

        elif s == 54:  # Audio Settings (시뮬레이션)
            val = self._pop()
            if cmd == '!': print(f"[VOL:{val}]", end='')
            elif cmd == '?': print(f"[TEMPO:{val}]", end='')
            elif cmd == '.': print(f"[WAVE:{val}]", end='')
            elif cmd == ',': print(f"[INST:{val}]", end='')

        elif s == 55:  # Reserved Audio
            pass

        # --- Group 14: Crypto (56-59) ---
        elif s == 56:  # Hash
            if cmd == '!':  # HASH (str_id -> hash값 하위32비트)
                sid = self._pop()
                s = self.strings.get(sid, "")
                h = hash(s) & 0xFFFFFFFF
                self._push(h)
            elif cmd == '?':  # MD5 (str_id -> 첫 8자를 정수로)
                sid = self._pop()
                s = self.strings.get(sid, "")
                md5 = hashlib.md5(s.encode()).hexdigest()[:8]
                self._push(int(md5, 16))
            elif cmd == '.':  # SHA1 (str_id -> 첫 8자를 정수로)
                sid = self._pop()
                s = self.strings.get(sid, "")
                sha1 = hashlib.sha1(s.encode()).hexdigest()[:8]
                self._push(int(sha1, 16))
            elif cmd == ',':  # SHA256 (str_id -> 첫 8자를 정수로)
                sid = self._pop()
                s = self.strings.get(sid, "")
                sha256 = hashlib.sha256(s.encode()).hexdigest()[:8]
                self._push(int(sha256, 16))

        elif s == 57:  # Encoding
            if cmd == '!':  # BASE64_ENC (str_id -> new_str_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                encoded = base64.b64encode(s.encode()).decode()
                new_id = self._new_id()
                self.strings[new_id] = encoded
                self._push(new_id)
            elif cmd == '?':  # BASE64_DEC (str_id -> new_str_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                try:
                    decoded = base64.b64decode(s.encode()).decode()
                except:
                    decoded = ""
                new_id = self._new_id()
                self.strings[new_id] = decoded
                self._push(new_id)
            elif cmd == '.':  # HEX_ENC (str_id -> new_str_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                encoded = s.encode().hex()
                new_id = self._new_id()
                self.strings[new_id] = encoded
                self._push(new_id)
            elif cmd == ',':  # HEX_DEC (str_id -> new_str_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                try:
                    decoded = bytes.fromhex(s).decode()
                except:
                    decoded = ""
                new_id = self._new_id()
                self.strings[new_id] = decoded
                self._push(new_id)

        elif s == 58:  # Simple Ciphers
            if cmd == '!':  # XOR_ENC (str_id, key -> new_str_id)
                key = self._pop()
                sid = self._pop()
                s = self.strings.get(sid, "")
                result = "".join(chr(ord(c) ^ key) for c in s)
                new_id = self._new_id()
                self.strings[new_id] = result
                self._push(new_id)
            elif cmd == '?':  # ROT13 (str_id -> new_str_id)
                sid = self._pop()
                s = self.strings.get(sid, "")
                result = []
                for c in s:
                    if 'a' <= c <= 'z':
                        result.append(chr((ord(c) - ord('a') + 13) % 26 + ord('a')))
                    elif 'A' <= c <= 'Z':
                        result.append(chr((ord(c) - ord('A') + 13) % 26 + ord('A')))
                    else:
                        result.append(c)
                new_id = self._new_id()
                self.strings[new_id] = "".join(result)
                self._push(new_id)
            elif cmd == '.':  # CAESAR (str_id, shift -> new_str_id)
                shift = self._pop() % 26
                sid = self._pop()
                s = self.strings.get(sid, "")
                result = []
                for c in s:
                    if 'a' <= c <= 'z':
                        result.append(chr((ord(c) - ord('a') + shift) % 26 + ord('a')))
                    elif 'A' <= c <= 'Z':
                        result.append(chr((ord(c) - ord('A') + shift) % 26 + ord('A')))
                    else:
                        result.append(c)
                new_id = self._new_id()
                self.strings[new_id] = "".join(result)
                self._push(new_id)
            elif cmd == ',':  # REVERSE_BITS (value -> reversed)
                val = self._pop()
                result = int('{:032b}'.format(val & 0xFFFFFFFF)[::-1], 2)
                self._push(result)

        elif s == 59:  # Crypto Utils
            if cmd == '!':  # GEN_KEY (length -> random str_id)
                length = self._pop()
                chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
                key = ''.join(random.choice(chars) for _ in range(length))
                new_id = self._new_id()
                self.strings[new_id] = key
                self._push(new_id)
            elif cmd == '?':  # CHECKSUM (str_id -> sum of bytes)
                sid = self._pop()
                s = self.strings.get(sid, "")
                self._push(sum(ord(c) for c in s) & 0xFFFFFFFF)
            elif cmd == '.':  # CRC_SIMPLE (str_id -> simple CRC)
                sid = self._pop()
                s = self.strings.get(sid, "")
                crc = 0
                for c in s:
                    crc ^= ord(c)
                    for _ in range(8):
                        if crc & 1:
                            crc = (crc >> 1) ^ 0xEDB88320
                        else:
                            crc >>= 1
                self._push(crc & 0xFFFFFFFF)
            elif cmd == ',':  # Reserved
                pass

        # --- Group 15: Meta (60-63) ---
        elif s == 60:  # Eval/Code
            if cmd == '!':  # EVAL (str_id) - Hak64 코드 실행
                sid = self._pop()
                code = self.strings.get(sid, "")
                # 새 인터프리터로 실행 (안전을 위해 상태 공유 안함)
                sub = HyperDimensionalHakbeom()
                sub.run(code)
                # 결과 스택의 맨 위를 현재 스택에 푸시
                if sub.stack:
                    self._push(sub.stack[-1])
            elif cmd == '?':  # CODE_LEN (현재 실행 중인 토큰 수)
                self._push(len(tokens))
            elif cmd == '.':  # PUSH_PC (현재 PC)
                self._push(current_pc)
            elif cmd == ',':  # TOKENS_LEFT (남은 토큰 수)
                self._push(len(tokens) - current_pc - 1)

        elif s == 61:  # Reflection
            if cmd == '!':  # REFLECT_STATE -> 현재 상태
                self._push(self.state)
            elif cmd == '?':  # REFLECT_STACK_SIZE
                self._push(len(self.stack))
            elif cmd == '.':  # REFLECT_HEAP_SIZE
                self._push(len(self.heap))
            elif cmd == ',':  # REFLECT_CALL_DEPTH
                self._push(len(self.call_stack))

        elif s == 62:  # Debug Tools
            if cmd == '!':  # BREAKPOINT (디버그 출력)
                print(f"\n[BP] PC={current_pc} State={self.state} Stack={self.stack[-5:]}")
            elif cmd == '?':  # DUMP_STRINGS
                print(f"\n[STRINGS] {self.strings}")
            elif cmd == '.':  # DUMP_ARRAYS
                print(f"\n[ARRAYS] {self.arrays}")
            elif cmd == ',':  # DUMP_ALL_DS
                print(f"\n[Q]{self.queues} [S]{self.sets} [M]{self.maps}")

        elif s == 63:  # System
            if cmd == '!':  # VERSION
                self._push(2)  # v2.0 (64-state)
            elif cmd == '?':  # FEATURE_COUNT (상태 수)
                self._push(64)
            elif cmd == '.':  # CMD_COUNT (명령어 수)
                self._push(256)  # 64 * 4
            elif cmd == ',':  # HALT (완전 정지)
                print("\n[HALT]")
                self.running = False
        
        return None  # PC 변경 없음

    def _new_id(self):
        """새 자료구조 ID 생성"""
        self.next_id += 1
        return self.next_id

# --- 실행 예제: "Hello" 출력하기 (ASCII) ---
# H(72), e(101), l(108), l(108), o(111)
# 숫자 만들기 힘드므로 상태 2(큰상수)와 상태 3(증감)을 이용
# 72 = 64 + 8 -> State 2에서 64 push, State 1에서 10 push -> State 3 DEC DEC
# 너무 복잡하므로 간단히 "72" 하나만 출력하는 코드 예시

# 로직:
# 1. State 2로 이동 (쿰쿰)
# 2. 64 PUSH (?) -> Stack: [64]
# 3. State 1로 이동 (척)
# 4. 10 PUSH (,) -> Stack: [64, 10]
# 5. State 4로 이동 (쿰쿰쿰)
# 6. SUB (?) -> 64 - 10 = 54 (틀렸네, ADD 써야지)
# 7. ... 이런 식으로 계산해서 72를 만듦
# 8. State 28로 이동해서 출력

# 학범이는 위대하므로, 그냥 코드를 실행해보겠습니다.
if __name__ == "__main__":
    print("=== Hyper-Dimensional Hakbeom Emulator v2.0 ===")
    interpreter = HyperDimensionalHakbeom()
    
    if len(sys.argv) > 1:
        # 파일 경로가 인자로 주어진 경우
        file_path = sys.argv[1]
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            print(f"📄 파일 실행: {file_path}\n")
            interpreter.run(code)
        except FileNotFoundError:
            print(f"❌ 파일을 찾을 수 없습니다: {file_path}")
        except Exception as e:
            print(f"❌ 오류 발생: {e}")
    else:
        # 인자 없으면 기본 테스트 코드 실행
        print("💡 사용법: python Haklang.py <파일경로.hak>")
        print("   예시: python Haklang.py examples/hello.hak\n")
        print("🔧 기본 테스트 코드 실행 중...\n")
        test_code = """
학범아 밥 먹자~
쿰, , 쿰쿰쿰! """ + ("쿰"*24) + """!
학범아 그만 먹어!
"""
        interpreter.run(test_code)
    
    print("\n=== 학범이가 밥을 다 먹었습니다 ===")