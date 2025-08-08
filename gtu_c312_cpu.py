class GTU_C312_CPU:
    def __init__(self, memory_size=20000):
        self.memory = [0] * memory_size
        self.instruction_pointer = 0
        self.instructions = []
        self.halted = False
        self.stack_pointer = memory_size
        self.kernel_mode = True
        self.blocked_cycles = 0
        self.instruction_counter = 0
        self.scheduler_entry_point = 71  # Make this configurable

    def set_scheduler_entry_point(self, address):
        """Set the address where the scheduler starts"""
        self.scheduler_entry_point = address

    def set_stack_pointer(self, sp):
        self.stack_pointer = sp

    def load_program(self, program):
        self.instructions = program 

    def push_stack(self, value):
        self.stack_pointer -= 1
        if self.stack_pointer < 0:
            raise Exception("Stack overflow")
        self._write_mem(self.stack_pointer, value)
        print(f"[STACK] SP={self.stack_pointer}, PUSH {value}")

    def pop_stack(self):
        if self.stack_pointer >= len(self.memory):
            raise Exception("Stack underflow")
        value = self._read_mem(self.stack_pointer)
        self.stack_pointer += 1
        print(f"[STACK] SP={self.stack_pointer}, POP → {value}")
        return value

    def _read_mem(self, addr):
        if not self.kernel_mode and addr < 1000:
           raise Exception(f"User mode access to kernel memory at {addr} denied.")
        return self.memory[addr]

    def _write_mem(self, addr, value):
        if not self.kernel_mode and addr < 1000:
            raise Exception(f"User mode write to kernel memory at {addr} denied.")
        self.memory[addr] = value

    def execute_next(self):
        # Check if we need to restore thread context FIRST
        if hasattr(self, '_pending_context_restore') and self._pending_context_restore:
            current_thread = self._read_mem(1500)
            self._pending_context_restore = False
            
            # Handle context restoration completely in Python
            if current_thread == 1:
                saved_pc = self._read_mem(110)
                saved_sp = self._read_mem(111)
                if saved_pc > 1100:  # Thread has run before
                    #print(f"[DEBUG] Restoring Thread 1 to PC={saved_pc}, SP={saved_sp}")
                    self.instruction_pointer = saved_pc
                    self.stack_pointer = saved_sp
                    self.kernel_mode = False
                    #   print("[DEBUG] Switched to USER mode for restored Thread 1")
                    return
                else:
                    #print("[DEBUG] Thread 1 first-time startup")
                    self.instruction_pointer = 420
                    return
            elif current_thread == 2:
                saved_pc = self._read_mem(116)
                saved_sp = self._read_mem(117)
                if saved_pc > 2100:  # Thread has run before
                    #print(f"[DEBUG] Restoring Thread 2 to PC={saved_pc}, SP={saved_sp}")
                    self.instruction_pointer = saved_pc
                    self.stack_pointer = saved_sp
                    self.kernel_mode = False
                    #print("[DEBUG] Switched to USER mode for restored Thread 2")
                    return
                else:
                    #print("[DEBUG] Thread 2 first-time startup")
                    self.instruction_pointer = 430
                    return
            elif current_thread == 3:  # ADD THREAD 3 SUPPORT
                saved_pc = self._read_mem(122)
                saved_sp = self._read_mem(123)
                if saved_pc > 3100:  # Thread has run before
                    #print(f"[DEBUG] Restoring Thread 3 to PC={saved_pc}, SP={saved_sp}")
                    self.instruction_pointer = saved_pc
                    self.stack_pointer = saved_sp
                    self.kernel_mode = False
                    #print("[DEBUG] Switched to USER mode for restored Thread 3")
                    return
                else:
                    #print("[DEBUG] Thread 3 first-time startup")
                    self.instruction_pointer = 450
                    return
    
    # Rest of your existing execute_next code...
        
        # Check bounds
        if self.instruction_pointer >= len(self.instructions):
            self.halted = True
            return

        instr = self.instructions[self.instruction_pointer]
        parts = instr.strip().split()
        op = parts[0]

        #print(f"[DEBUG] Executing: {instr} at IP={self.instruction_pointer}, Mode={'KERNEL' if self.kernel_mode else 'USER'}")

        # Special: JIF skips IP increment if taken
        if op == "JIF":
            address = int(parts[1])
            target = int(parts[2])
            condition_value = self._read_mem(address)
            #print(f"[DEBUG] JIF: mem[{address}]={condition_value}, target={target}")
            if condition_value <= 0:
                self.instruction_pointer = target
                #print(f"[DEBUG] JIF taken, jumping to {target}")
            else:
                self.instruction_pointer += 1
                #print(f"[DEBUG] JIF not taken, continuing to {self.instruction_pointer}")
            return
        # For all other instructions, increment IP first
        self.instruction_pointer += 1

        # Actual instruction implementations
        if op == "SET":
            val, addr = int(parts[1]), int(parts[2])
            self._write_mem(addr, val)

        elif op == "CPY":
            src, dst = int(parts[1]), int(parts[2])
            self._write_mem(dst, self._read_mem(src))

        elif op == "CPYI":
            ptr, dst = int(parts[1]), int(parts[2])
            self._write_mem(dst, self._read_mem(self._read_mem(ptr)))

        elif op == "ADD":
            val, addr = int(parts[1]), int(parts[2])
            self._write_mem(addr, self._read_mem(addr) + val)

        elif op == "ADDI":
            a1, a2 = int(parts[1]), int(parts[2])
            self._write_mem(a1, self._read_mem(a1) + self._read_mem(a2))

        elif op == "SUBI":
            a1, a2 = int(parts[1]), int(parts[2])
            self._write_mem(a2, self._read_mem(a1) - self._read_mem(a2))

        elif op == "PUSH":
            addr = int(parts[1])
            self.push_stack(self._read_mem(addr))

        elif op == "POP":
            addr = int(parts[1])
            self._write_mem(addr, self.pop_stack())

        elif op == "CALL":
            target = int(parts[1])
            self.push_stack(self.instruction_pointer)
            self.instruction_pointer = target
            return

        elif op == "RET":
            self.instruction_pointer = self.pop_stack()
            return

        elif op == "HLT":
            self.halted = True

        elif op == "USER":
            self.kernel_mode = False
            #print("[DEBUG] Switched to USER mode")

        # Replace your SYSCALL handler section in the CPU class:

        elif op == "SYSCALL":
            syscall_type = parts[1]
            if self.kernel_mode:
                raise Exception("Cannot make SYSCALL from kernel mode!")
            
            #print(f"[DEBUG] SYSCALL {syscall_type} from user mode")
            self.kernel_mode = True  # trap into kernel

            if syscall_type == "PRN":
                addr = int(parts[2])
                print(f"[OUTPUT] {self._read_mem(addr)}")
                self.blocked_cycles = 100
                self.memory[2] = self._read_mem(addr)
                # Return to user mode after PRN
                self.kernel_mode = False
                #print("[DEBUG] Returned to USER mode after PRN syscall")

            elif syscall_type == "HLT":
                #print(f"[DEBUG] Thread {self._read_mem(1500)} terminated")
                current_thread = self._read_mem(1500)
                if current_thread == 1:
                    self._write_mem(109, 3)  # Mark Thread 1 as terminated
                    self._write_mem(1500, 2)  # Switch to Thread 2
                    self._pending_context_restore = True
                    self.instruction_pointer = 200  # Context switch
                elif current_thread == 2:
                    self._write_mem(115, 3)  # Mark Thread 2 as terminated
                    self._write_mem(1500, 3)  # Switch to Thread 3
                    self._pending_context_restore = True
                    self.instruction_pointer = 200  # Context switch
                elif current_thread == 3:
                    self._write_mem(121, 3)  # Mark Thread 3 as terminated
                    self.halted = True  # All threads done

            elif syscall_type == "YIELD":
                #print(f"[DEBUG] YIELD: saving context and jumping to scheduler")
                
                current_thread = self._read_mem(1500)
                
                if current_thread == 1:
                    self._write_mem(110, self.instruction_pointer)
                    self._write_mem(111, self.stack_pointer)
                    #print(f"[DEBUG] Saved Thread 1 context: PC={self.instruction_pointer}, SP={self.stack_pointer}")
                elif current_thread == 2:
                    self._write_mem(116, self.instruction_pointer)
                    self._write_mem(117, self.stack_pointer)
                    #print(f"[DEBUG] Saved Thread 2 context: PC={self.instruction_pointer}, SP={self.stack_pointer}")
                elif current_thread == 3:  # ADD THREAD 3 SUPPORT
                    self._write_mem(122, self.instruction_pointer)
                    self._write_mem(123, self.stack_pointer)
                    #print(f"[DEBUG] Saved Thread 3 context: PC={self.instruction_pointer}, SP={self.stack_pointer}")
                
                # Set flag for potential context restoration
                self._pending_context_restore = True
                
                # Jump to context switch routine
                self.instruction_pointer = 200
                # STAY IN KERNEL MODE for scheduler
                return

            else:
                raise Exception(f"Unknown syscall: {syscall_type}")

        # ADD THIS - Missing else clause for unknown instructions
        else:
            raise Exception(f"Unknown instruction: {op}")

    def run(self, max_instructions=10000):
        instruction_count = 0
        quantum_counter = 0
        
        while not self.halted and instruction_count < max_instructions:
            if self.blocked_cycles > 0:
                self.blocked_cycles -= 1
            else:
                self.execute_next()
                instruction_count += 1
                
                # Add quantum management for round-robin
                if not self.kernel_mode:  # Only count user mode instructions
                    quantum_counter += 1
                    if quantum_counter >= 20:  # Time quantum expired
                        #print("[DEBUG] Time quantum expired, forcing yield")
                        # Force a context switch
                        self.kernel_mode = True
                        current_thread = self._read_mem(1500)
                        # Save context and switch
                        if current_thread == 1:
                            self._write_mem(110, self.instruction_pointer)
                            self._write_mem(111, self.stack_pointer)
                        elif current_thread == 2:
                            self._write_mem(116, self.instruction_pointer)
                            self._write_mem(117, self.stack_pointer)
                        elif current_thread == 3:  # ADD THIS
                            self._write_mem(122, self.instruction_pointer)
                            self._write_mem(123, self.stack_pointer)
                        
                        # **ADD THIS LINE** - Set the context restore flag
                        self._pending_context_restore = True
                        
                        self.instruction_pointer = 200  # Jump to context switch
                        quantum_counter = 0
            
        if instruction_count >= max_instructions:
            print(f"[WARNING] Stopped after {max_instructions} instructions to prevent infinite loop")
            return False
        return True

    def dump_memory(self, start=0, end=100):
        print(f"\n=== Memory Dump [{start}:{end}] ===")
        for i in range(start, end):
            if self.memory[i] != 0:
                print(f"Memory[{i}] = {self.memory[i]}")
        print("=== End Memory Dump ===\n")

    def dump_state(self):
        """Debug function to dump current CPU state"""
        print(f"\n=== CPU State ===")
        print(f"IP: {self.instruction_pointer}")
        print(f"SP: {self.stack_pointer}")
        print(f"Mode: {'KERNEL' if self.kernel_mode else 'USER'}")
        print(f"Halted: {self.halted}")
        print(f"Instruction Counter: {self.instruction_counter}")
        print(f"Blocked Cycles: {self.blocked_cycles}")
        if self.instruction_pointer < len(self.instructions):
            print(f"Next Instruction: {self.instructions[self.instruction_pointer]}")
        print("=== End CPU State ===\n")

def load_program_file(filename: str, cpu):
    with open(filename) as f:
        lines = f.readlines()

    in_data_section = False
    in_instr_section = False
    instr_map = {}

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line == "Begin Data Section":
            in_data_section = True
            continue
        elif line == "End Data Section":
            in_data_section = False
            continue
        elif line == "Begin Instruction Section":
            in_instr_section = True
            continue
        elif line == "End Instruction Section":
            in_instr_section = False
            continue

        if in_data_section:
            line = line.split("#")[0].strip()  # remove inline comments
            if not line:
                continue
            parts = line.split()
            if len(parts) >= 2:
                addr, val = parts[0], parts[1]
                cpu.memory[int(addr)] = int(val)

        elif in_instr_section:
            parts = line.split()
            line_num = int(parts[0])
            instr = " ".join(parts[1:])
            instr_map[line_num] = instr

    # Create sparse instruction array
    max_addr = max(instr_map.keys()) if instr_map else 0
    sparse_instrs = ["HLT"] * (max_addr + 1)  # Fill with HLT
    for addr, instr in instr_map.items():
        sparse_instrs[addr] = instr
    cpu.load_program(sparse_instrs)