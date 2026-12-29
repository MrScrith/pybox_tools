import getopt
import os
import struct
import sys


SOURCES = {
    0x0000: "JMP",
    0x0100: "MAR",
    0x0200: "MDR",
    0x0300: "GP0",
    0x0400: "GP1",
    0x0500: "GP2",
    0x0600: "GP3",
    0x0700: "GP4",
    0x0800: "ISR",
    0x0900: "PCR",
    0x0A00: "STR",
    0x0B00: "ALU",
    0x0F00: "FLG",
}

DESTINATIONS = {
    0x0000: "JMP",
    0x0020: "MAR",
    0x0040: "MDR",
    0x0060: "GP0",
    0x0080: "GP1",
    0x00A0: "GP2",
    0x00C0: "GP3",
    0x00E0: "GP4",
}

CONDITIONS = {
    0x0: "NOJ",
    0x2: "JGZ",
    0x4: "JEZ",
    0x6: "JGE",
    0x8: "JLZ",
    0xA: "JLE",
    0xC: "JNZ",
    0xE: "JMP",
}


def _decode(word, literal=None):
    opcode = word & 0xF000
    operation = word & 0x0001
    condition = CONDITIONS[word & 0x000E]
    source = SOURCES.get(word & 0x0F00)
    destination = DESTINATIONS.get(word & 0x00E0)

    if opcode == 0x0000 and operation == 0:
        if word & ~0x000E:
            return None
        instruction = "HLT"
    elif opcode == 0x1000:
        if operation == 0:
            if source is None or destination is None or word & ~0xFFEE:
                return None
            instruction = "CPY {} {}".format(source, destination)
        else:
            if destination is None or word & ~0xF0EF:
                return None
            instruction = "ST0 {}".format(destination)
    elif opcode == 0x2000:
        if operation == 0:
            if destination is None or word & ~0xF0EE:
                return None
            instruction = "ST1 {}".format(destination)
        else:
            if destination is None or word & ~0xF0FF or not word & 0x0010:
                return None
            instruction = "STN {}".format(destination)
    elif opcode in (0x3000, 0x4000, 0x5000):
        allowed_bits = 0xFF1F if opcode == 0x3000 else 0xFFEF
        if word & ~allowed_bits or source is None:
            return None
        names = {
            0x3000: ("INC", "DEC"),
            0x4000: ("ADD", "SUB"),
            0x5000: ("MUL", "DIV"),
        }
        name = names[opcode][operation]
        signed = "S" if word & 0x0010 else ""
        instruction = "{}{} {}".format(name, signed, source)
        if opcode != 0x3000:
            if destination is None:
                return None
            instruction += " {}".format(destination)
    elif opcode == 0x6000:
        if source is None or destination is None or word & ~0xFFEF:
            return None
        name = ("AND", "ORR")[operation]
        instruction = "{} {} {}".format(name, source, destination)
    elif opcode == 0x7000:
        if source is None or word & ~0xFF0F:
            return None
        name = ("NOT", "NEG")[operation]
        instruction = "{} {}".format(name, source)
    elif opcode == 0x8000:
        if source is None or word & ~0xFF0F:
            return None
        name = ("BSL", "BSR")[operation]
        instruction = "{} {}".format(name, source)
    elif opcode == 0x9000 and operation == 0:
        if destination is None or word & ~0xF0EE or literal is None:
            return None
        instruction = "SET {} 0x{:04X}".format(destination, literal)
    elif opcode == 0xA000:
        if word & ~0xF00F:
            return None
        instruction = ("FNC", "FNR")[operation]
    else:
        return None

    return "{} {}".format(instruction, condition)


def disassemble(binary):
    if len(binary) % 2:
        raise ValueError("Binary input must contain complete 16-bit words.")

    words = [
        struct.unpack("H", binary[offset:offset + 2])[0]
        for offset in range(0, len(binary), 2)
    ]
    lines = []
    index = 0
    while index < len(words):
        word = words[index]
        literal = words[index + 1] if index + 1 < len(words) else None
        line = _decode(word, literal)
        if line is None:
            lines.append(".WORD 0x{:04X}".format(word))
            index += 1
        else:
            lines.append(line)
            index += 2 if word & 0xF000 == 0x9000 else 1
    return lines


def main(argv):
    input_file = ""
    output_file = ""
    help_message = "disassembler.py -i <binaryFileName> -o <assemblyFileName> [-h]"
    try:
        options, _ = getopt.getopt(argv, "hi:o:", ["binfile=", "asmfile="])
    except getopt.GetoptError:
        print(help_message)
        sys.exit(2)

    for option, argument in options:
        if option == "-h":
            print(help_message)
            return
        if option in ("-i", "--binfile"):
            input_file = argument
        elif option in ("-o", "--asmfile"):
            output_file = argument

    if not input_file:
        print(help_message)
        sys.exit(2)
    if not output_file:
        output_file = os.path.splitext(input_file)[0] + ".asm"

    with open(input_file, "rb") as binary_file:
        lines = disassemble(binary_file.read())
    with open(output_file, "w") as assembly_file:
        assembly_file.write("\n".join(lines))
        if lines:
            assembly_file.write("\n")


if __name__ == "__main__":
    main(sys.argv[1:])
