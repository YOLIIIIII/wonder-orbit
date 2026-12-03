"""Personal start / explicit budget configuration / read-only usage / safe backup and restore."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import socket
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app import personal  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("start")
    commands.add_parser("usage")
    commands.add_parser("backup")
    configure = commands.add_parser("budget")
    for flag in ("requests", "tokens", "tavily-requests", "tavily-credits"):
        configure.add_argument("--" + flag, type=int, required=True)
    configure.add_argument("--confirm", action="store_true", required=True)
    restore = commands.add_parser("restore")
    restore.add_argument("source", type=Path)
    restore.add_argument("--confirm-target", required=True)
    args = parser.parse_args()
    if args.command == "usage":
        print(json.dumps(personal.read_usage(), ensure_ascii=False, indent=2))
    elif args.command == "start":
        for port in (8050, 5180):
            with socket.socket() as probe:
                try:
                    probe.bind(("127.0.0.1", port))
                except OSError:
                    raise ValueError(f"端口{port}已占用；请先停止旧服务") from None
        children = []
        try:
            children.append(
                subprocess.Popen([sys.executable, "scripts/explore_demo.py", "--mode", "personal"], cwd=ROOT)
            )
            for _ in range(120):
                if children[0].poll() is not None:
                    raise ValueError("个人后端启动失败；请检查上方配置提示")
                try:
                    with urllib.request.urlopen("http://127.0.0.1:8050/api/health", timeout=1) as response:
                        if json.load(response).get("personal_mode"):
                            break
                except OSError:
                    pass
                time.sleep(0.5)
            else:
                raise ValueError("个人后端启动超时")
            node = ROOT / ".tools/node/node_modules/node/bin/node.exe"
            children.append(
                subprocess.Popen(
                    [
                        str(node) if node.exists() else "node",
                        "node_modules/vite/bin/vite.js",
                        "--host",
                        "127.0.0.1",
                        "--port",
                        "5180",
                        "--strictPort",
                    ],
                    cwd=ROOT / "frontend",
                    env={**os.environ, "WONDER_API_TARGET": "http://127.0.0.1:8050"},
                )
            )
            print("个人使用 http://127.0.0.1:5180；Ctrl+C 停止服务", flush=True)
            while all(child.poll() is None for child in children):
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass
        finally:
            for child in reversed(children):
                if child.poll() is None:
                    child.terminate()
                child.wait()
    else:
        with personal.exclusive():
            if args.command == "budget":
                limits = personal.Limits(
                    requests=args.requests,
                    tokens=args.tokens,
                    tavily_requests=args.tavily_requests,
                    tavily_credits=args.tavily_credits,
                )
                stage = personal.HOME / "limits.tmp"
                stage.write_text(limits.model_dump_json(indent=2), encoding="utf-8")
                os.replace(stage, personal.HOME / "limits.json")
                print("累计停止阈值已确认；已有消耗保留。重启个人服务生效。")
            elif args.command == "backup":
                print(personal.backup())
            elif args.command == "restore":
                print("恢复完成，原档案已保护：", personal.restore(args.source, args.confirm_target))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
