import unittest

MAX_PAYLOAD = 32

def encode_frame(command, payload=b""):
    if len(payload) > 255:
        raise ValueError("payload length does not fit the wire header")
    return bytes((command, len(payload))) + payload

def decode_frame(frame):
    if len(frame) < 2:
        raise TimeoutError("incomplete header")
    command, length = frame[:2]
    if length > MAX_PAYLOAD:
        raise ValueError("oversized payload")
    if len(frame) != length + 2:
        raise TimeoutError("incomplete payload")
    return command, frame[2:]

class TcpProtocolTests(unittest.TestCase):
    def test_round_trip_preserves_binary_payload(self):
        self.assertEqual(decode_frame(encode_frame(0xE8, b"\x00\xff\x10")), (0xE8, b"\x00\xff\x10"))

    def test_zero_length_command_is_valid(self):
        self.assertEqual(decode_frame(encode_frame(0xE9)), (0xE9, b""))

    def test_partial_frames_are_rejected(self):
        with self.assertRaises(TimeoutError):
            decode_frame(b"\xE8")
        with self.assertRaises(TimeoutError):
            decode_frame(b"\xE8\x03ab")

    def test_oversized_payload_is_rejected(self):
        with self.assertRaises(ValueError):
            decode_frame(bytes((0xE8, MAX_PAYLOAD + 1)) + b"x" * (MAX_PAYLOAD + 1))

    def test_reconnect_accepts_a_fresh_frame(self):
        self.assertEqual(decode_frame(encode_frame(0xE9, b"one"))[1], b"one")
        self.assertEqual(decode_frame(encode_frame(0xE9, b"two"))[1], b"two")

if __name__ == "__main__":
    unittest.main()
