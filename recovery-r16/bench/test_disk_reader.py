import struct
import unittest
import zlib
from verify_disk_records import batch, block, log_records, varint

def vi(x):
    b = bytearray()
    while x >= 128:
        b.append((x & 127) | 128); x >>= 7
    b.append(x)
    return bytes(b)

def rec(kind, data):
    return b"\x00" * 4 + struct.pack("<HB", len(data), kind) + data

class DiskReaderTests(unittest.TestCase):
    def test_varint(self):
        for x in [0, 127, 128, 16384, 2**63-1]:
            b = vi(x)
            self.assertEqual(varint(b, 0), (x, len(b)))

    def test_put_delete_batch(self):
        b = struct.pack("<QI", 100, 2) + b"\x01\x03key\x05value\x00\x03key"
        self.assertEqual(list(batch(b)), [(b"key", 100, b"value"), (b"key", 101, None)])

    def test_log_complete_and_fragmented(self):
        b = rec(1, b"one") + rec(2, b"t") + rec(3, b"w") + rec(4, b"o")
        self.assertEqual(list(log_records(b)), [b"one", b"two"])

    def test_truncated_tail_ignored(self):
        self.assertEqual(list(log_records(rec(1, b"ok") + rec(1, b"cut")[:-1])), [b"ok"])

    def test_prefix_block_all_recorded_compressions(self):
        entries = b"\x00\x03\x01keyA" + b"\x02\x01\x01zB"
        raw = entries + struct.pack("<II", 0, 1)
        for compression in [0, 2, 4]:
            if compression == 0:
                payload = raw
            elif compression == 2:
                payload = zlib.compress(raw)
            else:
                encoder = zlib.compressobj(wbits=-15)
                payload = encoder.compress(raw) + encoder.flush()
            self.assertEqual(list(block(payload + bytes([compression]), 0, len(payload))),
                             [(b"key", b"A"), (b"kez", b"B")])

if __name__ == "__main__":
    unittest.main()
