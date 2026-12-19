#!/usr/bin/env python3
"""Run ./local-tests/smoke-linux.py /absolute/path/to/installed/mscore
Requires Linux user/network namespaces, xvfb-run, xauth, xwininfo, strace and pdfinfo.
Use --check-trace FILE to check saved strace output without starting a GUI.
"""
import ipaddress
import os
from pathlib import Path
import re
import signal
import subprocess as sp
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
SCORE = HERE.parent / 'demos/Amazing_grace.mscz'
CALLS = 'connect,sendto,sendmsg,sendmmsg'
DEST = re.compile(r'\{sa_family=AF_INET6?\b[^}]*')
ADDRESS = re.compile(r'(?:inet_addr\(|inet_pton\(AF_INET6,\s*)"([^"]+)"')


def check_trace(path):
    failed = False
    with path.open(errors='replace') as lines:
        for number, line in enumerate(lines, 1):
            if not re.search(r'\b(?:connect|sendto|sendmsg|sendmmsg)\(', line):
                continue
            for dest in DEST.findall(line):
                match = ADDRESS.search(dest)
                if match:
                    ip = ipaddress.ip_address(match[1])
                    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
                        ip = ip.ipv4_mapped
                    if ip.is_loopback:
                        continue
                # Failed attempts and undecodable Internet destinations count too.
                print(f'FAIL startup trace line {number}: {dest}', file=sys.stderr)
                failed = True
    return int(failed)


def visible_window():
    tree = sp.check_output(['xwininfo', '-root', '-tree'], text=True, timeout=5)
    for window in re.findall(r'^\s*(0x[0-9a-f]+) .*?\s\d{2,}x\d{2,}[+-]', tree, re.M):
        info = sp.run(['xwininfo', '-id', window], capture_output=True, timeout=5)
        if b'Map State: IsViewable' in info.stdout:
            return True
    return False


def run(binary):
    trace = Path('startup.trace')
    cmd = ['strace', '-f', '-v', '-e', 'trace=' + CALLS, '-o', str(trace), binary]
    with sp.Popen(cmd, start_new_session=True) as gui:
        try:
            try:
                gui.wait(timeout=15)
                started = False
            except sp.TimeoutExpired:
                started = visible_window() and gui.poll() is None
        finally:
            for sig in (signal.SIGTERM, signal.SIGKILL):
                try:
                    os.killpg(gui.pid, sig)
                except ProcessLookupError:
                    break
                time.sleep(0.3)
    failed = check_trace(trace)
    if not started or not trace.stat().st_size:
        print('FAIL: expected a visible GUI after 15s and a nonempty trace', file=sys.stderr)
        failed = 1
    elif not failed:
        print('PASS: visible GUI at 15s; no traced non-loopback destinations')

    pdf = Path.cwd() / 'export.pdf'
    sp.run([binary, '-o', pdf, SCORE], timeout=90, check=True)
    info = sp.check_output(['pdfinfo', pdf], timeout=10)
    if not re.search(rb'^Pages:\s+[1-9]\d*$', info, re.M):
        print('FAIL: no PDF pages', file=sys.stderr)
        return 1
    print(f'PASS: {SCORE.name} exported to PDF ({pdf.stat().st_size} bytes)')
    return failed


def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--check-trace':
        return check_trace(Path(sys.argv[2]))
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    binary = Path(sys.argv[1]).absolute()
    if not binary.is_file() or not os.access(binary, os.X_OK):
        sys.exit(f'Not executable: {binary}')
    with tempfile.TemporaryDirectory(dir=HERE, prefix='smoke-') as tmp:
        runtime = Path(tmp) / 'runtime'
        runtime.mkdir(mode=0o700)
        env = dict(PATH=os.environ['PATH'], HOME=tmp, TMPDIR=tmp, LANG='C.UTF-8',
                   XDG_RUNTIME_DIR=str(runtime), QT_QPA_PLATFORM='xcb')
        # No external interfaces. Never fall back to the host network.
        cmd = ['unshare', '-Urn', 'xvfb-run', '-a', '-s', '-screen 0 1280x900x24 -nolisten tcp',
               sys.executable, '-B', '-c',
               'import runpy, sys; sys.exit(runpy.run_path(sys.argv[1])["run"](sys.argv[2]))',
               str(Path(__file__).resolve()), str(binary)]
        return sp.call(cmd, cwd=tmp, env=env)


if __name__ == '__main__':
    sys.exit(main())
