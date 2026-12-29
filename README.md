# pybox_tools
Tools for compiling code for the PyBox CPU project

`assembler.py` converts PyBox assembly into binary. `disassembler.py` converts
binary back into assembly that can be assembled again:

```sh
python assembler.py -i program.asm -o program.bin
python disassembler.py -i program.bin -o recovered.asm
python assembler.py -i recovered.asm -o recovered.bin
```

The disassembler uses `.WORD 0xNNNN` for reserved or unrecognized words; the
assembler supports this directive so those words are preserved during
round-tripping. The input binary must contain complete 16-bit words.

The CPU for this code can be found in my processor_test java project, eventually I would like both a physical implementation (FPGA of some sort) and a Minecraft implementation (similer functionality to the computer in the Redpower 2 mod, except not using the Forth programming language, something more C like).

This repo will be fleshed out a bit more to include a compiler, documentation, and any other tools I deem necessary for writing code for the PyBox CPU.
