import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bzt_qhcp import Message, encode, decode, encode_json, decode_json, FrameError

class ProtocolTests(unittest.TestCase):
    def test_roundtrip_binary(self):
        m = Message(7, 123, bytes(range(256))*10, 3)
        self.assertEqual(decode(encode(m)), m)
    def test_json_roundtrip(self):
        frame = encode_json({"savol":"Holat?", "n":4}, msg_type=1, sequence=9)
        m, obj = decode_json(frame)
        self.assertEqual(m.sequence, 9)
        self.assertEqual(obj["n"], 4)
    def test_corruption_detected(self):
        f = bytearray(encode(Message(1, 0, b"answer")))
        f[-1] ^= 1
        with self.assertRaises(FrameError): decode(f)
    def test_truncation_detected(self):
        f = encode(Message(1, 0, b"x"))
        with self.assertRaises(FrameError): decode(f[:-1])
    def test_trailing_bytes_rejected(self):
        f = encode(Message(1, 0, b"x")) + b"x"
        with self.assertRaises(FrameError): decode(f)
    def test_oversize_rejected(self):
        with self.assertRaises(ValueError):
            encode(Message(1, 0, b"1234"), max_payload=3)

if __name__ == "__main__": unittest.main()
