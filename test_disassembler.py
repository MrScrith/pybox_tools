import io
import struct
import unittest

import assembler
import disassembler


class DisassemblerTests(unittest.TestCase):
    def assemble(self, source):
        binary = io.BytesIO()
        assembler.parseAsm(io.StringIO(source), binary, False)
        return binary.getvalue()

    def test_disassembly_reassembles_instructions(self):
        source = "\n".join([
            "HLT",
            "CPY GP1 GP2 JNZ",
            "ST0 MDR JGZ",
            "ST1 GP0 JEZ",
            "STN GP4",
            "INCS GP3 JLE",
            "DEC GP0 JMP",
            "ADDS MAR GP1 JGE",
            "SUB GP2 GP4",
            "MULS GP3 GP0 JNZ",
            "DIV GP4 MDR",
            "AND FLG GP2 JGZ",
            "ORR GP0 GP1",
            "NOT PCR JGE",
            "NEG STR JLE",
            "BSL ALU JNZ",
            "BSR ISR JEZ",
            "SET GP2 0xBEEF JGZ",
            "FNC JLE",
            "FNR JMP",
        ])
        binary = self.assemble(source)
        decoded = "\n".join(disassembler.disassemble(binary))
        self.assertEqual(self.assemble(decoded), binary)

    def test_reserved_words_are_preserved(self):
        binary = struct.pack("HHHH", 0x1234, 0x3020, 0xFFFF, 0x9000)
        decoded = "\n".join(disassembler.disassemble(binary))
        self.assertEqual(
            decoded,
            ".WORD 0x1234\n.WORD 0x3020\n.WORD 0xFFFF\n.WORD 0x9000",
        )
        self.assertEqual(self.assemble(decoded), binary)

    def test_rejects_partial_word(self):
        with self.assertRaisesRegex(ValueError, "complete 16-bit words"):
            disassembler.disassemble(b"\x00")


if __name__ == "__main__":
    unittest.main()
