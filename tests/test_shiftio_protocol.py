import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
I2C = (ROOT / "i2c_functions.cpp").read_text(encoding="utf-8")
DEFINES = (ROOT / "defines.h").read_text(encoding="utf-8")


class ShiftIoProtocolTests(unittest.TestCase):
    def test_commands_have_distinct_protocol_flags(self):
        self.assertIn("#define EXIOSHIFTIN  0xEB", DEFINES)
        self.assertIn("#define EXIOSHIFTOUT 0xEC", DEFINES)

    def test_payload_is_bounded_by_i2c_safe_limit(self):
        self.assertIn("EXIO_SHIFT_MAX_BYTES = 16", I2C)
        self.assertIn("n > EXIO_SHIFT_MAX_BYTES", I2C)

    def test_shift_in_requires_exact_configuration_payload(self):
        self.assertIn("if (numBytes != 5)", I2C)
        self.assertIn("responseLength = 1 + n", I2C)

    def test_shift_out_rejects_truncated_or_mismatched_payloads(self):
        self.assertIn("if (numBytes < 6)", I2C)
        self.assertIn("if (numBytes != (5 + n))", I2C)
        self.assertIn("exioShiftOutBytes(clk, latch, data, &buffer[5], n)", I2C)


if __name__ == "__main__":
    unittest.main()
