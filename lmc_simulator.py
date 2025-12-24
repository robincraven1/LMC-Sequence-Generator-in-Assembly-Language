import sys

class LMC:
    def __init__(self):
        self.memory = [0] * 100
        self.pc = 0
        self.accumulator = 0
        self.labels = {}
        self.program = []
        self.inputs = []
        self.output_buffer = []
        self.halted = False

    def load_program(self, filepath):
        with open(filepath, 'r') as f:
            lines = f.readlines()

        # Pass 1: Handle labels and clean lines
        clean_lines = []
        for line in lines:
            # Remove comments
            line = line.split('#')[0].strip()
            if not line:
                continue

            parts = line.split()
            label = None
            instruction = None
            operand = None

            # Heuristic for labels: valid mnemonics
            mnemonics = {'IN', 'OUT', 'STA', 'STO', 'LDA', 'ADD', 'SUB', 'BR', 'BRZ', 'BRP', 'HLT', 'DAT'}

            if parts[0] in mnemonics:
                instruction = parts[0]
                if len(parts) > 1:
                    operand = parts[1]
            else:
                label = parts[0]
                if len(parts) > 1:
                    instruction = parts[1]
                    if len(parts) > 2:
                        operand = parts[2]

            clean_lines.append({'label': label, 'op': instruction, 'arg': operand})

        # Register labels to memory addresses
        for i, cmd in enumerate(clean_lines):
            if i >= 100:
                raise ValueError("Program too large for LMC (max 100 steps)")
            if cmd['label']:
                self.labels[cmd['label']] = i

        # Pass 2: Assemble to machine code (simplified representation)
        for i, cmd in enumerate(clean_lines):
            op = cmd['op']
            arg = cmd['arg']

            # Resolve argument if it's a label
            val = 0
            if arg:
                if arg in self.labels:
                    val = self.labels[arg]
                elif arg.isdigit():
                    val = int(arg)
                else:
                     # Handle "DAT 665" where 665 is the value
                     # or "LDA NUMBER" where NUMBER is a label
                     pass

            # We'll store a tuple for ease of execution instead of pure int codes
            # Standard LMC codes: 1=ADD, 2=SUB, 3=STO, 5=LDA, 6=BR, 7=BRZ, 8=BRP, 901=IN, 902=OUT, 0=HLT
            # But we can just execute the op string directly in python
            self.memory[i] = {'op': op, 'arg_val': val, 'raw_arg': arg}

    def run(self, input_values, max_cycles=10000):
        self.inputs = list(input_values)
        self.inputs.reverse() # pop from end
        cycles = 0

        while not self.halted and cycles < max_cycles:
            if self.pc >= 100:
                print("Error: PC out of bounds")
                break

            cmd = self.memory[self.pc]
            if not isinstance(cmd, dict):
                # Data execution protection normally, but LMC allows executing data as 000 (HLT)
                if cmd == 0:
                    op = 'HLT'
                else:
                    print(f"Error: Invalid instruction at {self.pc}")
                    break
            else:
                op = cmd['op']
                val = cmd['arg_val']

            self.pc += 1
            cycles += 1

            if op == 'IN':
                if self.inputs:
                    self.accumulator = self.inputs.pop()
                    # print(f"Input: {self.accumulator}")
                else:
                    try:
                        user_in = input("Input required: ")
                        self.accumulator = int(user_in)
                    except EOFError:
                        print("Error: unexpected end of input")
                        self.halted = True

            elif op == 'OUT':
                print(f"Output: {self.accumulator}")
                self.output_buffer.append(self.accumulator)

            elif op == 'LDA':
                self.accumulator = self.memory[val]['arg_val'] if isinstance(self.memory[val], dict) and self.memory[val]['op'] == 'DAT' else val
                # Wait, LDA loads contents of address `val`
                # In my memory representation, if it's an instruction, we interpret it as a number?
                # LMC treating code as data is advanced. Let's assume standard DAT usage.
                # If memory[val] is a dict (instruction/DAT), we need its value.
                target = self.memory[val]
                if isinstance(target, dict):
                    # If it uses DAT, the value is in arg_val
                    # If it's an instruction, it's roughly op*100 + arg
                    # Let's simplify: User code uses DAT for variables.
                    self.accumulator = target['arg_val']
                else:
                    self.accumulator = target

            elif op == 'STO' or op == 'STA':
                # Store accumulator into address `val`
                # We need to preserve the dict structure if it was a DAT, or overwrite.
                # Simplest is to just overwrite the 'arg_val' if it's a DAT,
                # Or create a new DAT-like entry.
                self.memory[val] = {'op': 'DAT', 'arg_val': self.accumulator, 'raw_arg': None}

            elif op == 'ADD':
                target = self.memory[val]
                add_val = target['arg_val'] if isinstance(target, dict) else target
                self.accumulator += add_val

            elif op == 'SUB':
                target = self.memory[val]
                sub_val = target['arg_val'] if isinstance(target, dict) else target
                self.accumulator -= sub_val

            elif op == 'BR':
                self.pc = val

            elif op == 'BRZ':
                if self.accumulator == 0:
                    self.pc = val

            elif op == 'BRP':
                # LMC BRP: Branch if Positive (>= 0)
                if self.accumulator >= 0:
                    self.pc = val

            elif op == 'HLT':
                self.halted = True
                # print("Halted.")

            elif op == 'DAT':
                pass # Executing data does nothing usually, or acts as HLT(000) if value 0
                # But here we just passed it.

            else:
                print(f"Unknown opcode: {op}")
                self.halted = True

            # Wrap accumulator (standard LMC is 0-999 usually, but behavior varies.
            # The assignment implies handling numbers > 999 is an error condition checked by code,
            # so we should probably allow unbounded or standard 3-digit wrap.
            # However, the user code CHECKS for overflow "SUB MAX2... BRP OVER".
            # This suggests the accumulator CAN hold values > 999 temporarily or the check logic handles it.
            # LMC is usually 0-999. If acc becomes negative, BRP fails.
            # Python integers are infinite. I will NOT clamp, to allow the logic to work as written
            # (especially the negative check).

        if cycles >= max_cycles:
            print(f"Cycle limit reached ({max_cycles})")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python lmc_simulator.py <file.txt> [input inputs...]")
        sys.exit(1)

    sim = LMC()
    sim.load_program(sys.argv[1])

    inputs = []
    if len(sys.argv) > 2:
        inputs = [int(x) for x in sys.argv[2:]]

    sim.run(inputs)
