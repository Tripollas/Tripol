#!/usr/bin/env python3
"""Measure actual SDK button replies against a TLS Gateway and REST loopback fixture."""

import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import signal
import socket
import socketserver
import ssl
import statistics
import struct
import subprocess
import sys
import tempfile
from threading import Condition, Thread
import time
from urllib.parse import parse_qs, urlsplit
import zlib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'compiler'))
from test_native_discord import client_frame, exact, frame, request

TOKEN = 'local-button-fixture'
BOT = {'id': '100000000000000001', 'username': 'Fixture', 'discriminator': '0', 'avatar': None, 'bot': True}
ACTOR = {'id': '100000000000000002', 'username': 'Reader', 'discriminator': '0', 'avatar': None, 'bot': False}
APP = {'id': BOT['id'], 'name': 'Fixture', 'description': '', 'icon': None, 'flags': 0, 'bot_public': False,
       'bot_require_code_grant': False, 'owner': ACTOR, 'verify_key': '', 'rpc_origins': []}
CHANNEL = {'id': '100000000000000003', 'type': 1, 'recipients': [ACTOR]}


def certificate(directory):
    cert, key = directory / 'ca.pem', directory / 'key.pem'
    subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                    '-subj', '/CN=Button fixture', '-addext',
                    'subjectAltName=IP:127.0.0.1,DNS:discord.com,DNS:gateway.discord.gg',
                    '-keyout', key, '-out', cert], check=True, capture_output=True)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert, key)
    return cert, context


def interaction(number):
    ident = str(200000000000000000 + number)
    message = {'id': '100000000000000004', 'channel_id': CHANNEL['id'], 'author': BOT,
               'type': 0, 'content': 'Press Confirm', 'attachments': [], 'embeds': [], 'mentions': [],
               'mention_roles': [], 'pinned': False, 'mention_everyone': False, 'flags': 0,
               'timestamp': '2026-01-01T00:00:00Z', 'edited_timestamp': None,
               'components': [{'type': 1, 'components': [{'type': 2, 'style': 1,
                                                          'label': 'Confirm', 'custom_id': 'confirm'}]}]}
    return {'id': ident, 'application_id': APP['id'], 'token': 'local-' + str(number), 'type': 3, 'version': 1,
            'data': {'component_type': 2, 'custom_id': 'confirm'}, 'locale': 'en-US', 'user': ACTOR,
            'channel_id': CHANNEL['id'], 'channel': CHANNEL, 'message': message, 'app_permissions': '0',
            'attachment_size_limit': 10485760, 'entitlements': [], 'authorizing_integration_owners': {}}


def http_response(peer, value=None):
    payload = b'' if value is None else json.dumps(value, separators=(',', ':')).encode()
    status = '204 No Content' if value is None else '200 OK'
    content_type = 'Content-Type: application/json\r\n' if value is not None else ''
    peer.sendall((f'HTTP/1.1 {status}\r\n{content_type}'
                  f'Content-Length: {len(payload)}\r\n\r\n').encode() + payload)


class Fixture(socketserver.ThreadingTCPServer):
    daemon_threads = True

    def __init__(self, context, native, count, heartbeat_ms):
        super().__init__(('127.0.0.1', 0), Peer)
        self.context = context
        self.count = count
        self.heartbeat_ms = heartbeat_ms
        self.endpoint = f'https://127.0.0.1:{self.server_address[1]}'
        self.gateway = 'wss://gateway.discord.gg' if native else self.endpoint.replace('https:', 'wss:')
        self.expected = {}
        self.rows = {}
        self.condition = Condition()
        self.ready = 0
        self.intents = None
        self.failure = None


class Peer(socketserver.BaseRequestHandler):
    def handle(self):
        server = self.server
        self.request.settimeout(8)
        self.request.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        try:
            # Native libcurl uses its normal CONNECT handshake. Both paths run
            # through the same TLS connection handler after that handshake.
            if self.request.recv(1, socket.MSG_PEEK) == b'C':
                with self.request.makefile('rb') as stream:
                    line, _ = request(stream)
                assert line[:2] in (['CONNECT', 'discord.com:443'], ['CONNECT', 'gateway.discord.gg:443'])
                self.request.sendall(b'HTTP/1.1 200 Connection established\r\n\r\n')
            with server.context.wrap_socket(self.request, server_side=True) as peer, peer.makefile('rb') as stream:
                while True:
                    line, headers = request(stream)
                    if not line:
                        return
                    method, target, _ = line
                    path = urlsplit(target).path
                    if headers.get('upgrade', '').lower() == 'websocket':
                        self.gateway(peer, stream, target, headers)
                        return
                    if method == 'GET':
                        if path.endswith('/gateway/bot') or path.endswith('/gateway'):
                            value = {'url': server.gateway, 'shards': 1,
                                     'session_start_limit': {'total': 1000, 'remaining': 1000,
                                                             'reset_after': 1000, 'max_concurrency': 1}}
                        elif path.endswith('/users/@me'):
                            value = BOT
                        elif path.endswith('/oauth2/applications/@me') or path.endswith('/applications/@me'):
                            value = APP
                        elif path.endswith('/commands'):
                            value = []
                        else:
                            raise AssertionError(f'Unexpected GET {path}')
                        http_response(peer, value)
                        continue
                    assert method == 'POST' and re.fullmatch(r'/api/v10/interactions/\d+/local-\d+/callback', path), path
                    ident, token = path.split('/')[-3:-1]
                    raw = exact(stream, int(headers['content-length']))
                    received = time.monotonic_ns()
                    body = json.loads(raw)
                    assert body['type'] == 4 and body['data']['flags'] == 64 and body['data']['content'] == 'Confirmed', body
                    assert body['data'].get('allowed_mentions', {}).get('parse', []) == []
                    assert token == server.expected[ident]
                    query = parse_qs(urlsplit(target).query)
                    response = None
                    if query.get('with_response', ['false'])[0] in ('1', 'true'):
                        response = {'interaction': {'id': ident, 'type': 3, 'response_message_ephemeral': True}}
                    http_response(peer, response)
                    with server.condition:
                        assert 'http_received_ns' not in server.rows[ident], 'duplicate reply'
                        server.rows[ident].update(http_received_ns=received, http_written_ns=time.monotonic_ns())
                        server.condition.notify_all()
        except (OSError, AssertionError, KeyError, ValueError) as error:
            if not isinstance(error, (BrokenPipeError, ConnectionResetError, ssl.SSLEOFError)) or not self.complete():
                server.failure = str(error)

    def complete(self):
        return sum('http_received_ns' in row for row in self.server.rows.values()) == self.server.count

    def gateway(self, peer, stream, target, headers):
        server = self.server
        accept = base64.b64encode(hashlib.sha1((headers['sec-websocket-key'] +
                                  '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest())
        peer.sendall(b'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
                     b'Sec-WebSocket-Accept: ' + accept + b'\r\n\r\n')
        compression = zlib.compressobj() if 'compress=zlib-stream' in target else None

        def send(op, data, seq=None, kind=None):
            payload = json.dumps({'op': op, 'd': data, 's': seq, 't': kind}, separators=(',', ':')).encode()
            if compression:
                frame(peer, 2, compression.compress(payload) + compression.flush(zlib.Z_SYNC_FLUSH))
            else:
                frame(peer, 1, payload)

        send(10, {'heartbeat_interval': server.heartbeat_ms})
        while True:
            opcode, payload = client_frame(stream)
            assert opcode == 1
            info = json.loads(payload)
            if info['op'] == 1:
                send(11, None)
                continue
            assert info['op'] == 2 and info['d']['token'] == TOKEN
            server.intents = info['d'].get('intents', 0)
            assert server.intents == 1
            break
        send(0, {'v': 10, 'user': BOT, 'session_id': 'loopback', 'resume_gateway_url': server.gateway,
                 'guilds': [], 'private_channels': [], 'application': {'id': APP['id'], 'flags': 0}}, 1, 'READY')
        server.ready = time.monotonic_ns()
        time.sleep(0.15)
        for number in range(server.count):
            data = interaction(number)
            ident = data['id']
            server.expected[ident] = data['token']
            server.rows[ident] = {'gateway_sent_ns': time.monotonic_ns()}
            send(0, data, number + 2, 'INTERACTION_CREATE')
            with server.condition:
                assert server.condition.wait_for(lambda: 'http_received_ns' in server.rows[ident], timeout=6), 'missing button callback'
        try:
            opcode, payload = client_frame(stream)
            if opcode == 8:
                frame(peer, 8, payload or struct.pack('!H', 1000))
        except (OSError, AssertionError):
            if not self.complete():
                raise


def rss_tree(pid):
    pending = [pid]
    total = 0
    while pending:
        current = pending.pop()
        try:
            base = Path(f'/proc/{current}')
            status = (base / 'status').read_text()
            match = re.search(r'^VmRSS:\s*(\d+)', status, re.MULTILINE)
            total += int(match[1]) if match else 0
            pending.extend(map(int, (base / 'task' / str(current) / 'children').read_text().split()))
        except (FileNotFoundError, ProcessLookupError):
            pass
    return total


def percentile(values, n):
    return sorted(values)[max(0, math.ceil(len(values) * n / 100) - 1)]


def execute(command, native, context, cert, warmup, count, timeout_s, heartbeat_ms):
    with Fixture(context, native, warmup + count, heartbeat_ms) as server, tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
        thread = Thread(target=server.serve_forever, kwargs={'poll_interval': 0.02})
        thread.start()
        proxy = server.endpoint.replace('https:', 'http:')
        env = {key: value for key, value in os.environ.items() if not key.lower().endswith('_proxy')}
        env.update(DISCORD_TOKEN=TOKEN, BUTTON_ENDPOINT=server.endpoint, BUTTON_COUNT=str(warmup + count),
                   NODE_EXTRA_CA_CERTS=str(cert), TRIPOL_CA_BUNDLE=str(cert), BUTTON_CA=str(cert))
        if native:
            for name in ('https_proxy', 'HTTPS_PROXY', 'wss_proxy', 'WSS_PROXY', 'all_proxy', 'ALL_PROXY'):
                env[name] = proxy
        before = time.monotonic_ns()
        child = subprocess.Popen(command, stdout=output, stderr=errors, env=env, start_new_session=True)
        try:
            rss = 0
            observed_rss = []
            next_sample = before
            while True:
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    child.returncode = os.waitstatus_to_exitcode(status)
                    break
                now = time.monotonic_ns()
                resident = rss_tree(child.pid)
                rss = max(rss, resident)
                if now >= next_sample:
                    observed_rss.append([round((now - before) / 1e9, 3), resident])
                    next_sample = now + 1_000_000_000
                if server.failure or now - before > timeout_s * 1_000_000_000:
                    os.killpg(child.pid, signal.SIGTERM)
                    pid, status, usage = os.wait4(child.pid, 0)
                    child.returncode = os.waitstatus_to_exitcode(status)
                    break
                time.sleep(0.005)
            output.seek(0)
            errors.seek(0)
            stdout = output.read().decode(errors='replace')
            stderr = errors.read().decode(errors='replace')
            assert not server.failure and child.returncode == 0, (server.failure, child.returncode, stdout, stderr)
            rows = []
            for line in stdout.splitlines():
                if not line.startswith('sample '):
                    continue
                _, ident, *times = line.split()
                arrived, decided, built, acknowledged = map(int, times)
                observed = server.rows[ident]
                sent = observed['gateway_sent_ns']
                written = observed['http_written_ns']
                received = observed['http_received_ns']
                assert sent <= arrived <= decided <= built <= received <= acknowledged
                rows.append({'id': ident, 'receive_ns': arrived-sent, 'callback_ns': decided-arrived,
                             'reply_build_ns': built-decided, 'http_submit_ns': received-built,
                             'http_confirmation_ns': acknowledged-received, 'http_ns': acknowledged-built,
                             'total_ns': acknowledged-sent, 'fixture_http_write_ns': written-received})
            assert len(rows) == warmup+count and len({row['id'] for row in rows}) == warmup+count
            rows.sort(key=lambda row: int(row['id']))
            return {'startup_ns': server.ready-before, 'peak_rss_kib': rss,
                    'cpu_ms': (usage.ru_utime+usage.ru_stime)*1000, 'intents': server.intents,
                    'elapsed_s': (time.monotonic_ns() - before) / 1e9, 'rss_by_second': observed_rss,
                    'samples': rows[warmup:]}
        finally:
            server.shutdown()
            thread.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tripol', type=Path, required=True)
    parser.add_argument('--tripol-before', type=Path)
    parser.add_argument('--launcher', type=Path, required=True)
    parser.add_argument('--python', type=Path, default=Path(sys.executable))
    parser.add_argument('--node', default='node')
    parser.add_argument('--typescript', type=Path, default=HERE / 'dist/button.cjs')
    parser.add_argument('--runs', type=int, default=5)
    parser.add_argument('--count', type=int, default=40)
    parser.add_argument('--warmup', type=int, default=5)
    parser.add_argument('--timeout', type=int, default=25, help="seconds per process")
    parser.add_argument('--heartbeat-ms', type=int, default=10000, help="loopback Gateway heartbeat interval")
    parser.add_argument('--only', choices=('TRIPOL', 'Python', 'JavaScript', 'TypeScript'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if platform.system() != 'Linux' or min(args.runs, args.count) < 1 or args.warmup < 0 or args.timeout < 1 or not 1000 <= args.heartbeat_ms <= 300000:
        parser.error('Expected Linux, positive runs/count and nonnegative warmup')
    commands = {'TRIPOL': [args.launcher.resolve(), args.tripol.resolve()],
                'Python': [args.python.absolute(), HERE / 'button.py'],
                'JavaScript': [args.node, HERE / 'button.cjs'],
                'TypeScript': [args.node, args.typescript.resolve()]}
    if args.tripol_before:
        commands['TRIPOL before'] = [args.launcher.resolve(), args.tripol_before.resolve()]
    if args.only:
        commands = {args.only: commands[args.only]}
    samples = {label: [] for label in commands}
    with tempfile.TemporaryDirectory(prefix='tripol-button-') as path:
        cert, context = certificate(Path(path))
        labels = list(commands)
        for selection in labels:
            execute(commands[selection], selection.startswith('TRIPOL'), context, cert, 0, 1, args.timeout, args.heartbeat_ms)
        for round_index in range(args.runs):
            offset = round_index % len(labels)
            for label in labels[offset:] + labels[:offset]:
                samples[label].append(execute(commands[label], label.startswith('TRIPOL'), context, cert, args.warmup, args.count, args.timeout, args.heartbeat_ms))
    summary = {}
    for label, runs in samples.items():
        rows = [row for run in runs for row in run['samples']]
        summary[label] = {metric: {f'p{n}': percentile([row[metric] for row in rows], n) for n in (50, 95, 99)}
                          for metric in rows[0] if metric.endswith('_ns')}
        summary[label].update({field: statistics.median([run[field] for run in runs])
                               for field in ('startup_ns', 'peak_rss_kib', 'cpu_ms')})
    versions = {}
    if 'Python' in commands:
        versions['Python'] = json.loads(subprocess.check_output([
            args.python, '-c', 'import aiohttp, discord, json, platform; '
            'print(json.dumps({"python":platform.python_version(), "discord.py":discord.__version__, "aiohttp":aiohttp.__version__}))'
        ], text=True))
    if 'JavaScript' in commands or 'TypeScript' in commands:
        versions['Node'] = json.loads(subprocess.check_output([
            args.node, '-e', 'console.log(JSON.stringify({node:process.version,discordjs:require("discord.js").version}))'
        ], cwd=HERE, text=True))
    binaries = {label: hashlib.sha256(command[-1].read_bytes()).hexdigest()
                for label, command in commands.items() if label.startswith('TRIPOL')}
    if binaries:
        binaries['launcher'] = hashlib.sha256(args.launcher.read_bytes()).hexdigest()
    cpu = next(line.split(':', 1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines()
               if line.startswith('model name'))
    args.out.write_text(json.dumps({'platform': platform.platform(), 'cpu': cpu,
                                    'affinity': sorted(os.sched_getaffinity(0)), 'versions': versions,
                                    'binary_sha256': binaries, 'runs': args.runs, 'per_run': args.count,
                                    'warmup': args.warmup, 'heartbeat_ms': args.heartbeat_ms, 'summary': summary, 'samples': samples}, indent=2)+'\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
