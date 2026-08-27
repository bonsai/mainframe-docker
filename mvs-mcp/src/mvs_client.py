import os
import socket
import time
from dataclasses import dataclass, field


@dataclass
class MVSClient:
    host: str = "localhost"
    port: int = 3270
    _sock: socket.socket | None = None
    _buffer: bytearray = field(default_factory=bytearray, repr=False)

    def connect(self) -> None:
        if self._sock:
            return
        self._sock = socket.create_connection((self.host, self.port), timeout=10)
        self._negotiate()

    def _negotiate(self) -> None:
        """Minimal TN3270 negotiation: IAC DO TN3270, IAC WILL EOR."""
        self._sock.sendall(b"\xff\xfd\x28")   # IAC DO TN3270 (device-type)
        self._sock.sendall(b"\xff\xfb\x01")    # IAC WILL ECHO
        self._sock.sendall(b"\xff\xfb\x1f")    # IAC WILL EOR
        time.sleep(0.5)
        self._recv_raw()

    def _recv_raw(self, size: int = 4096) -> bytes:
        try:
            data = self._sock.recv(size)
            self._buffer.extend(data)
            return data
        except socket.timeout:
            return b""

    def send_raw(self, data: bytes) -> None:
        self.connect()
        self._sock.sendall(data)

    def send_aid(self, aid: int, key: int = 0) -> None:
        """Send AID (attention identifier) + key."""
        self.connect()
        payload = bytes([aid, key])
        # Wrap in TN3270 data: IAC EOR
        self._sock.sendall(b"\xff\x00" + payload + b"\xff\xef")
        time.sleep(0.3)
        self._recv_raw()

    def send_text(self, text: str) -> None:
        """Send text as EBCDIC-encoded 3270 input."""
        ebcdic = text.encode("cp037", errors="replace")
        self.send_raw(b"\xff\x00" + ebcdic + b"\xff\xef")
        time.sleep(0.3)
        self._recv_raw()

    def read_screen(self) -> str:
        """Read current screen buffer and extract printable characters."""
        self.connect()
        self._buffer.clear()
        self._recv_raw(8192)
        return self._decode_screen(self._buffer)

    def _decode_screen(self, data: bytes) -> str:
        """Extract printable ASCII from 3270 data stream."""
        result = []
        i = 0
        while i < len(data):
            b = data[i]
            if b == 0xFF:
                i += 1
                if i < len(data):
                    cmd = data[i]
                    if cmd in (0xF5, 0xF7):
                        i += 3
                    elif cmd in (0x40, 0xC1, 0xC9):
                        i += 3
                    elif cmd == 0x11:
                        i += 3
                    elif cmd == 0x12:
                        i += 4
                    elif cmd == 0x13:
                        i += 3
                    elif cmd == 0x01:
                        pass
            else:
                if 0x40 <= b <= 0xFE:
                    result.append(chr(b - 0x40 + 0x20) if b < 0x80 else ".")
                elif b == 0x00:
                    result.append(" ")
            i += 1
        return "".join(result)

    def close(self) -> None:
        if self._sock:
            self._sock.close()
            self._sock = None
