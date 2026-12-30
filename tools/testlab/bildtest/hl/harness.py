# Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba).
"""Python driver for gbaharness (libmgba) plus Satoru-specific helpers."""
import os, subprocess, struct

HERE = os.path.dirname(os.path.abspath(__file__))
NM = os.path.join(os.environ.get("DEVKITARM", "/opt/devkitpro/devkitARM"), "bin", "arm-none-eabi-nm")


def symbols(elf):
    out = {}
    for l in subprocess.run([NM, elf], capture_output=True, text=True).stdout.splitlines():
        p = l.split()
        if len(p) == 3:
            out[p[2]] = int(p[0], 16)
    return out


class Harness:
    answers = True      # Satoru's questions (from v1.30 on: delete it? replace it? load it?) get their second answer, yes
    asked = 600         # so many frames more one may come up after a key, or the start

    def __init__(self, gba_path, stderr=subprocess.DEVNULL, save=None, sram_kb=32):
        """save: path of the GBA battery save to use (kept across runs, written on close);
        sram_kb: 32 (mGBA's usual SRAM) or 64 (like many flash carts)."""
        args = [os.path.join(HERE, "build", "gbaharness"), gba_path] + ([save, str(sram_kb)] if save else [])
        self.p = subprocess.Popen(args, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=stderr, text=True, bufsize=1)

    def cmd(self, line):
        if line.startswith("keys ") and int(line[5:], 16) & 0x00D:      # A, Select, Start
            self.asked = 300
        self.p.stdin.write(line + "\n")
        self.p.stdin.flush()
        out = []
        while True:
            l = self.p.stdout.readline()
            if not l:
                raise RuntimeError("harness died during %r" % line)
            l = l.rstrip("\n")
            if l == "ok":
                return out
            out.append(l)

    def frames(self, n):
        self.cmd("frames %d" % n)
        if self.asked > 0:
            self.asked -= n
            if self.answers and n >= 10 and self.question():
                self.cmd("frames 40")                       # (keys do not count in its first half second)
                for k in (0x080, 0, 0x001, 0):              # Down, A
                    self.cmd("keys %x" % k)
                    self.cmd("frames 8")
                self.asked = 300
                self.cmd("frames %d" % n)

    def question(self):
        """Is one of Satoru's questions on screen (sram.c ask_run)? Its answers are in rows 12 and 14 of the menu's text, with
        a chip ('=') in front, and there is nothing in rows 13 and 15 (a list has no gaps)."""
        cells = struct.unpack("<128H", self.read(0x06000000 + 9 * 2048 + (11 + 12) * 64, 256))   # (namestest.py SCREENBASE)
        tiles = [c & 0x3FF for c in cells]
        empty = lambda row: all(t in (0, ord("^") - 42) for t in tiles[row * 32:row * 32 + 30])
        return tiles[0] == tiles[64] == ord("=") - 42 and empty(1) and empty(3) and not empty(0) and not empty(2)

    def answer(self, syms, frames=240):
        """For what has to be watched from its first moment on: waits for the question that a key just pressed brings up, and
        answers it with yes. When this returns the key is up, and what it does has not begun. (Builds before v1.30: nothing)"""
        if "ask_run" not in syms:
            return
        for _ in range(frames // 5):
            self.cmd("frames 5")
            if self.question():
                for k, n in (0, 40), (0x080, 8), (0, 8), (0x001, 4):
                    self.cmd("keys %x" % k)
                    self.cmd("frames %d" % n)
                self.cmd("keys 0")
                break
        self.asked = 0

    def stepframes(self, n): self.cmd("stepframes %d" % n)
    def step(self, n=1): self.cmd("step %d" % n)

    def stats(self):
        """(total, idle) GBA cycles of stepped execution since the last call."""
        total, idle = map(int, self.cmd("stats")[0].split())
        return total, idle
    def cycles(self): return int(self.cmd("cycles")[0])
    def frame(self): return int(self.cmd("frame")[0])
    def read(self, addr, n): return bytes.fromhex(self.cmd("r %x %d" % (addr, n))[0])
    def write(self, addr, data): self.cmd("w %x %s" % (addr, data.hex()))
    def u32(self, addr): return struct.unpack("<I", self.read(addr, 4))[0]
    def shot(self, path): self.cmd("shot %s" % path)
    def until(self, addr, maxframes, cond=None):
        """cond = (reg, delta, byte): also require byte at gprs[reg]+delta == byte."""
        extra = " %d %d %x" % cond if cond else ""
        return self.cmd("until %x %d%s" % (addr, maxframes, extra))[0] == "hit"
    def regs(self): return [int(x, 16) for x in self.cmd("regs")[0].split()]
    def stepall(self, on=True): self.cmd("stepall %d" % (1 if on else 0))

    def stackstats(self):
        """(lowest user/system SP, lowest IRQ SP) seen while stepping since the last call.
        PC and LR at the lowest user SP are kept in self.deepest, the lowest user SP in EWRAM (sram.c LIST_STACK)
        in self.ewram_sp, the lowest one in IWRAM outside of interrupts in self.main_sp, its PC and LR in
        self.main_at, and how deep interrupts went below the SP they came at in self.irq_depth."""
        usr, irq, pc, lr, self.ewram_sp, self.main_sp, mpc, mlr, self.irq_depth = (
            int(x, 16) for x in self.cmd("stackstats")[0].split())
        self.deepest, self.main_at = (pc, lr), (mpc, mlr)
        return usr, irq

    def close(self):
        try:
            self.cmd("quit")
        except Exception:
            pass
        self.p.wait(timeout=10)


class Satoru:
    """Satoru-aware view: GB frame counter, GB memory via memmap_tbl, unthrottled mode."""
    OFF_FRAME, OFF_MEMMAP = 1204, 1088

    def __init__(self, h, syms):
        self.h, self.s = h, syms
        self.g = syms["GLOBAL_PTR_BASE"]

    def boot(self, max_frames=300):
        """Run until Satoru's opcode table is set up, before any GB code has executed.
        (GB code already runs during the ROM menu fade-in via run(0), so waiting for the
        final run(1) can miss tests that finish within their first few frames.)"""
        for _ in range(max_frames):
            if self.opcode_handler(0x40) and self.gb_frame() == 0:
                if "_lockup" in self.s and self.s["_lockup"] not in (self.opcode_handler(0xED),
                                                                     self.opcode_handler(0xFD)):
                    self.h.frames(1)    # the table is set up, but cpu_reset has not yet pointed the
                    continue            # illegal opcodes at _lockup (the exit opcode $ED among them).
                                        # $ED or $FD: a game's hack may have taken one of them since
                return
            self.h.frames(1)
        raise RuntimeError("Satoru opcode table never initialised")

    def started(self):
        return self.h.u32(self.g + self.OFF_MEMMAP) != 0

    def unthrottle(self):
        """Satoru's fast mode. Only sticks once run(1) has started (run() clears it).
        Test runs use normal mode; whether fast mode changes GB-visible behaviour is unverified."""
        self.h.write(self.s["novblankwait"], b"\x01")
    def gb_frame(self): return self.h.u32(self.g + self.OFF_FRAME)
    def opcode_handler(self, op): return self.h.u32(self.g + op * 4)

    def gb_read(self, addr, n):
        base = self.h.u32(self.g + self.OFF_MEMMAP + (addr >> 12) * 4)
        return self.h.read((base + addr) & 0xffffffff, n)

    def run_gb_frames(self, n, step=30, max_gba_frames=None, absolute=False):
        target = n if absolute else self.gb_frame() + n
        start = self.h.frame()
        while self.gb_frame() < target:
            if max_gba_frames is not None and self.h.frame() - start > max_gba_frames:
                return False
            # coarse steps, then single frames so runs stop on the same GB frame regardless of speed
            self.h.stepframes(step if target - self.gb_frame() > step + 2 else 1)
        return True
