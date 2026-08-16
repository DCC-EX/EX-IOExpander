import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
I2C = (ROOT / "i2c_functions.cpp").read_text(encoding="utf-8")
DEFINES = (ROOT / "defines.h").read_text(encoding="utf-8")
SHIFTIO = (ROOT / "shiftio_functions.cpp").read_text(encoding="utf-8")


def function_body(source, signature):
    start = source.index(signature)
    opening = source.index("{", start)
    depth = 0
    for position in range(opening, len(source)):
        if source[position] == "{":
            depth += 1
        elif source[position] == "}":
            depth -= 1
            if depth == 0:
                return source[opening:position + 1]
    raise AssertionError(f"Unclosed function: {signature}")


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

    def test_shift_in_latches_once_for_a_chained_transaction(self):
        helper = function_body(SHIFTIO, "static uint8_t shiftInByte_phys")
        transaction = function_body(SHIFTIO, "void exioShiftInBytes")
        load = transaction[transaction.index("// Load the whole shift-register chain once") :]

        self.assertNotIn("pLatch", helper)
        self.assertEqual(load.count("digitalWrite(pLatch, HIGH)"), 1)
        self.assertEqual(load.count("digitalWrite(pLatch, LOW)"), 1)
        self.assertIn("out[i] = shiftInByte_phys(pClk, pData);", transaction)


if __name__ == "__main__":
    unittest.main()
