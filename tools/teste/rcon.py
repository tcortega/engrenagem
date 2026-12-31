#!/usr/bin/env python3
"""Manda comandos para o servidor de teste: rcon.py "list" "time set day" """
import socket, struct, sys

class Rcon:
    def __init__(self, host="127.0.0.1", port=25598, password="local-test"):
        self.s = socket.create_connection((host, port), 20)
        self.s.settimeout(40)
        self._send(3, password)

    def _read(self, n):
        b = b""
        while len(b) < n:
            c = self.s.recv(n - len(b))
            if not c:
                raise EOFError("servidor fechou a conexao")
            b += c
        return b

    def _send(self, kind, body):
        d = struct.pack("<ii", 7, kind) + body.encode() + b"\0\0"
        self.s.sendall(struct.pack("<i", len(d)) + d)
        return self._read(struct.unpack("<i", self._read(4))[0])[8:-2].decode(errors="replace")

    def __call__(self, cmd):
        return self._send(2, cmd)

if __name__ == "__main__":
    r = Rcon()
    for cmd in sys.argv[1:]:
        print(">", cmd, "\n ", r(cmd))
