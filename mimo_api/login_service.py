"""Launch ``scripts/login_capture.py`` from the web panel and hot-reload the cookie."""
from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
from collections import deque
from dataclasses import replace
from typing import Deque, Dict, Optional

from .config import CONFIG, PROJECT_ROOT, _load_cookie

SCRIPT = os.path.join(PROJECT_ROOT, "scripts", "login_capture.py")
MAX_LOG_LINES = 300


class LoginService:
    """One browser-login job at a time, with its output captured for the panel."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._process: Optional["subprocess.Popen[str]"] = None
        self._log: Deque[str] = deque(maxlen=MAX_LOG_LINES)
        self._started = 0.0
        self._returncode: Optional[int] = None
        self._message = ""

    def _reload_cookie(self) -> None:
        """Read the freshly written cookies.json into the live config."""
        try:
            fresh = _load_cookie(replace(CONFIG, cookie=""))
        except Exception:
            return
        if not fresh:
            return
        CONFIG.cookie = fresh
        try:
            from .mimo_client import mimo_client

            # The old session may have been cached as valid for five minutes.
            mimo_client._auth_checked_at = 0.0
            mimo_client.react_enabled = None
        except Exception:
            pass

    def _watch(self, process: "subprocess.Popen[str]") -> None:
        try:
            if process.stdout is not None:
                for raw in process.stdout:
                    line = raw.rstrip("\r\n")
                    with self._lock:
                        self._log.append(line)
        finally:
            code = process.wait()
            with self._lock:
                self._returncode = code
                if code == 0:
                    self._reload_cookie()
                    self._message = "登录成功，Cookie 已更新并立即生效"
                else:
                    self._message = "登录未完成，请查看日志"

    def _snapshot_locked(self) -> Dict[str, object]:
        process = self._process
        running = process is not None and process.poll() is None
        return {
            "running": running,
            "returncode": self._returncode,
            "log": "\n".join(self._log),
            "message": self._message,
            "started": self._started,
        }

    def status(self) -> Dict[str, object]:
        with self._lock:
            return self._snapshot_locked()

    def start(self) -> Dict[str, object]:
        with self._lock:
            if self._process is not None and self._process.poll() is None:
                return self._snapshot_locked()
            if not os.path.exists(SCRIPT):
                return {
                    "running": False,
                    "returncode": 1,
                    "log": f"找不到登录脚本：{SCRIPT}",
                    "message": "登录脚本不存在",
                    "started": 0.0,
                }

            self._log.clear()
            self._started = time.time()
            self._returncode = None
            self._message = "等待浏览器登录（最长 5 分钟）…"

            env = dict(os.environ)
            env["PYTHONIOENCODING"] = "utf-8"
            env["PYTHONUNBUFFERED"] = "1"
            try:
                process = subprocess.Popen(
                    [sys.executable, SCRIPT],
                    cwd=PROJECT_ROOT,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                    env=env,
                )
            except Exception as exc:
                self._returncode = 1
                self._message = f"无法启动登录脚本：{exc}"
                return self._snapshot_locked()
            self._process = process

        threading.Thread(target=self._watch, args=(process,), daemon=True).start()
        return self.status()


login_service = LoginService()
