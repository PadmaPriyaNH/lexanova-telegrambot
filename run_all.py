import os
import sys
import time
import subprocess
import signal
from urllib import request, error
import threading

# Simple HTTP readiness check without extra dependencies
def http_ready(url: str, timeout_secs: int = 30) -> bool:
    start = time.time()
    while time.time() - start < timeout_secs:
        try:
            with request.urlopen(url, timeout=3) as resp:
                # Any 2xx is ready
                if 200 <= resp.status < 300:
                    return True
        except error.HTTPError as e:
            # 4xx/5xx indicate the server is answering -> consider ready
            return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


def start_process(name: str, script: str, cwd: str) -> subprocess.Popen:
    python_exe = sys.executable or "python"
    cmd = [python_exe, script]
    print(f"[runner] Starting {name}: {cmd} (cwd={cwd})")
    return subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def stream_output(name: str, proc: subprocess.Popen):
    if proc.stdout is None:
        return
    for line in iter(proc.stdout.readline, ''):
        if not line:
            break
        print(f"[{name}] {line}", end='')


def terminate_process(proc: subprocess.Popen, name: str):
    if proc.poll() is not None:
        return
    print(f"[runner] Terminating {name} (pid={proc.pid})...")
    try:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            print(f"[runner] Force killing {name} (pid={proc.pid})...")
            proc.kill()
    except Exception as e:
        print(f"[runner] Error terminating {name}: {e}")


def main():
    project_root = os.path.dirname(os.path.abspath(__file__))
    dir_interview = os.path.join(project_root, 'interview-interface')
    dir_bot = os.path.join(project_root, 'lexanova-bot')

    # Start System B (Analyzer) first
    proc_b = start_process('system_b', 'system_b.py', dir_interview)
    threading.Thread(target=stream_output, args=('system_b', proc_b), daemon=True).start()
    # Wait for analyzer to be reachable on :5000
    if not http_ready('http://127.0.0.1:5000/', timeout_secs=40):
        print('[runner] ERROR: system_b did not become ready on http://127.0.0.1:5000')
        terminate_process(proc_b, 'system_b')
        sys.exit(1)
    print('[runner] system_b is ready on http://127.0.0.1:5000')

    # Start System A (Frontend)
    proc_a = start_process('system_a', 'system_a.py', dir_interview)
    threading.Thread(target=stream_output, args=('system_a', proc_a), daemon=True).start()
    if not http_ready('http://127.0.0.1:8000/', timeout_secs=40):
        print('[runner] ERROR: system_a did not become ready on http://127.0.0.1:8000')
        terminate_process(proc_a, 'system_a')
        terminate_process(proc_b, 'system_b')
        sys.exit(1)
    print('[runner] system_a is ready on http://127.0.0.1:8000')

    # Start Telegram bot
    proc_bot = start_process('telegram_bot', 'mainfile.py', dir_bot)
    threading.Thread(target=stream_output, args=('telegram_bot', proc_bot), daemon=True).start()

    print('\n[runner] All services started:')
    print('  - Analyzer (System B): http://127.0.0.1:5000')
    print('  - Interview UI (System A): http://127.0.0.1:8000')
    print('  - Telegram Bot: running')
    print('\n[runner] Press Ctrl+C to stop all services.')

    try:
        # Stream outputs and keep the main process alive
        while True:
            # Monitor unexpected exits
            for name, proc in [('system_b', proc_b), ('system_a', proc_a), ('telegram_bot', proc_bot)]:
                ret = proc.poll()
                if ret is not None:
                    print(f"[runner] {name} exited with code {ret}. Shutting down...")
                    raise KeyboardInterrupt
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        terminate_process(proc_bot, 'telegram_bot')
        terminate_process(proc_a, 'system_a')
        terminate_process(proc_b, 'system_b')
        print('[runner] All services stopped.')


if __name__ == '__main__':
    main()
