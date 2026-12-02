"""Record real Gitlogue output as a browser-playable asciicast (Python 3.11+).

Requires gitlogue on PATH; Windows also requires pywinpty.
"""

import codecs
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import signal
import struct
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
COLS, ROWS, DURATION = 88, 30, 35

# Map Gitlogue's pinned Monokai RGB colors to the player's CSS-controlled ANSI palette.
PORTFOLIO_COLORS = {
    "39;40;34": 0, "51;51;45": 0, "249;38;114": 1,
    "166;226;46": 2, "230;219;116": 3, "102;217;239": 4,
    "174;129;255": 5, "248;248;242": 7, "117;113;94": 8,
    "253;151;31": 9,
}


def apply_portfolio_theme(recording):
    def replace_color(match):
        index = PORTFOLIO_COLORS.get(match[2])
        return f"{match[1]};5;{index}" if index is not None else match[0]

    pending = ""
    for event in recording[1:]:
        output = pending + event[2]
        incomplete = re.search(r"\x1b(?:\[[0-9;]*)?$", output)
        pending = incomplete[0] if incomplete else ""
        if incomplete:
            output = output[:incomplete.start()]
        event[2] = re.sub(
            r"\x1b\[([0-9;]*)m",
            lambda match: "\x1b[" + re.sub(
                r"(38|48);2;(\d+;\d+;\d+)(?=;|$)", replace_color, match[1],
            ) + "m",
            output,
        )
    if pending:
        recording[-1][2] += pending


@contextmanager
def terminal(command):
    environment = {**os.environ, "TERM": "xterm-256color", "COLORTERM": "truecolor"}
    environment.pop("NO_COLOR", None)
    if os.name == "nt":
        from winpty import PTY

        process = PTY(COLS, ROWS)
        process.spawn(command[0], cwd=str(ROOT), cmdline=" " + subprocess.list2cmdline(command[1:]),
                      env="\0".join(f"{key}={value}" for key, value in environment.items()) + "\0")
        try:
            yield lambda: process.read(blocking=False)
        finally:
            if process.isalive():
                os.kill(process.pid, signal.SIGTERM)
    else:
        import fcntl
        import pty
        import select
        import termios

        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(ROOT)
            fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
            os.execve(command[0], command, environment)

        decoder = codecs.getincrementaldecoder("utf-8")("replace")

        def read():
            if not select.select([fd], [], [], 0.05)[0]:
                return ""
            try:
                return decoder.decode(os.read(fd, 65536))
            except OSError as error:
                raise RuntimeError("Gitlogue exited before the recording finished") from error

        try:
            yield read
        finally:
            os.close(fd)
            os.kill(pid, signal.SIGTERM)
            os.waitpid(pid, 0)


def main():
    executable = shutil.which("gitlogue")
    if not executable:
        raise SystemExit("Install Gitlogue and add it to PATH before recording.")
    revisions = subprocess.check_output(
        ["git", "rev-list", "--max-count=6", "HEAD"], cwd=ROOT, text=True,
    ).splitlines()
    revision = f"{revisions[-1]}..HEAD" if len(revisions) > 1 else "HEAD"
    command = [executable, "--commit", revision, "--order", "desc", "--loop",
               "--speed", "2", "--theme", "monokai", "--background=false",
               "--ignore", "*.lock", "--ignore", "dist/**", "--ignore", "package-lock.json"]
    recording = [{"version": 2, "width": COLS, "height": ROWS,
                  "title": "Gitlogue / Ceyju / React-based-portfolio", "command": subprocess.list2cmdline(command[1:])}]
    start = time.monotonic()
    with terminal(command) as read:
        while time.monotonic() - start < DURATION:
            output = read()
            if output:
                recording.append([round(time.monotonic() - start, 4), "o", output])
            else:
                time.sleep(0.01)
    if len(recording) < 10 or not any("\x1b[" in event[2] for event in recording[1:]):
        raise SystemExit("Gitlogue did not produce a terminal replay; keeping the existing recording.")
    apply_portfolio_theme(recording)
    destination = ROOT / "public" / "gitlogue.cast"
    destination.write_text("\n".join(json.dumps(event, ensure_ascii=False) for event in recording) + "\n", encoding="utf-8")
    print(f"Recorded {len(recording) - 1} terminal frames to {destination}")


if __name__ == "__main__":
    main()
