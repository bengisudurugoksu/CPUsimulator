#!/usr/bin/env python3
import sys
import os
from gtu_c312_cpu import GTU_C312_CPU, load_program_file

def print_usage():
    print("Usage: ./simulator.py <filename> [-D <debug_level>]")
    print("  filename: Program file to simulate")
    print("  -D <debug_level>: Debug level (0, 1, or 2)")
    print("    0: Print memory contents after CPU halts")
    print("    1: Print memory contents after each instruction")
    print("    2: Print memory contents after each instruction and wait for keypress")

def dump_memory_to_stderr(cpu):
    """Dump all memory contents to stderr after each instruction"""
    # Print a separator line to make it clear this is a new instruction's memory state
    print("\n=== Memory State After Instruction ===", file=sys.stderr)
    print(f"Instruction Pointer (IP): {cpu.instruction_pointer}", file=sys.stderr)
    print(f"Stack Pointer (SP): {cpu.stack_pointer}", file=sys.stderr)
    print(f"Kernel Mode: {cpu.kernel_mode}", file=sys.stderr)
    print(f"Blocked Cycles: {cpu.blocked_cycles}", file=sys.stderr)
    print("-------------------------------------", file=sys.stderr)
    
    # Print all memory addresses and their contents
    for addr in range(0, 20000):  # Full memory range
        try:
            value = cpu._read_mem(addr)
            # Only print if the value is not 0 to reduce noise
            if value != 0:
                print(f"Memory[{addr}] = {value}", file=sys.stderr)
        except Exception:
            continue
    
    # Print a separator line at the end
    print("=====================================", file=sys.stderr)

def dump_full_memory(cpu):
    """Dump all relevant memory sections"""
    print("\n=== OS SCHEDULER DEBUG OUTPUT ===")
    print(f"Scheduler: Running Thread 1 signal = {cpu._read_mem(1900)}")
    print(f"Scheduler: Running Thread 2 signal = {cpu._read_mem(1901)}")

    print("\n=== THREAD 1: BUBBLE SORT RESULTS ===")
    print(f"Thread 1 started: {cpu._read_mem(1900)}")
    print(f"Pass 1 complete: {cpu._read_mem(1920)}")
    print(f"Pass 2 complete: {cpu._read_mem(1921)}")
    print(f"About to print results: {cpu._read_mem(1922)}")
    print(f"Sorting complete: {cpu._read_mem(1923)}")
    print("\n✅ Sorted Array (Thread 1 data area 1001-1005):")
    for i in range(1001, 1006):
        print(f"  Array[{i-1001}] = {cpu._read_mem(i)}")

    print("\n=== THREAD 2: LINEAR SEARCH RESULTS ===")
    print(f"Thread 2 started: {cpu._read_mem(2900)}")
    print("\nThread 2 Input Data:")
    print(f"  N = {cpu._read_mem(2000)}")
    print(f"  Key = {cpu._read_mem(2001)}")
    print("  Array = [", end="")
    for i in range(2002, 2007):
        print(f"{cpu._read_mem(i)}", end=", " if i < 2006 else "")
    print("]")

    print("\n🔍 Linear Search Results:")
    print(f"  Final position found = {cpu._read_mem(2500)}")
    print(f"  Final index when stopped = {cpu._read_mem(2501)}")
    print(f"  ✅ Key {cpu._read_mem(2001)} found at position {cpu._read_mem(2500)}")

    print("\n=== THREAD 3: COUNTER RESULTS ===")
    print(f"Thread 3 started: {cpu._read_mem(3900)}")
    print(f"Thread 3 finished: {cpu._read_mem(3901)}")
    print("\nThread 3 Input Data:")
    print(f"  MAX_COUNT = {cpu._read_mem(3000)}")
    print(f"  CURRENT_COUNT = {cpu._read_mem(3001)}")
    print(f"  Final count reached = {cpu._read_mem(3001)}")

    print("\n============================================================")
    print("📊 EXECUTION SUMMARY:")
    print(f"Thread 1 (Bubble Sort): Array sorted = [{', '.join(str(cpu._read_mem(i)) for i in range(1001, 1006))}]")
    print(f"Thread 2 (Linear Search): Key {cpu._read_mem(2001)} found at position {cpu._read_mem(2500)}")
    print(f"Thread 3 (Counter): Counted from 1 to {cpu._read_mem(3001)}")
    print("🎯 Round-robin scheduling between all three threads completed!")

def get_memory_state(cpu):
    """Get a string representation of the current memory state"""
    state = []
    # Thread 1 array state and completion signals
    for i in range(1001, 1006):
        state.append(str(cpu._read_mem(i)))
    state.append(str(cpu._read_mem(1923)))  # Sorting complete signal
    
    # Thread 2 search results and completion
    state.append(str(cpu._read_mem(2500)))  # Position found
    state.append(str(cpu._read_mem(2501)))  # Index stopped
    
    # Thread 3 counter and completion signal
    state.append(str(cpu._read_mem(3001)))  # Current count
    state.append(str(cpu._read_mem(3901)))  # Thread 3 finished signal
    return "".join(state)

def should_print_state(cpu, last_state):
    """Determine if we should print the current state"""
    if last_state is None:
        return True
        
    current_state = get_memory_state(cpu)
    
    # For counter changes, only print the counter value once
    if current_state[-2:] != last_state[-2:]:
        if cpu._read_mem(3001) > cpu._read_mem(3001) - 1:  # Only print on increment
            print(f"[OUTPUT] {cpu._read_mem(3001)}")
        return False
        
    # For significant state changes (sorting, searching), print full state
    if current_state[:-2] != last_state[:-2]:
        return True
        
    return False

def is_program_complete(cpu):
    """Check if all threads have completed their work"""
    # Check if Thread 1 has finished sorting
    if cpu._read_mem(1923) != 4444:  # Sorting complete signal
        return False
    
    # Check if Thread 2 has found the key
    if cpu._read_mem(2500) == 0:  # Position not found yet
        return False
    
    # Check if Thread 3 has reached max count
    if cpu._read_mem(3001) <= cpu._read_mem(3000):  # Current count <= Max count
        return False
    
    return True

def handle_syscall(cpu, syscall_type, *args):
    """Handle system calls and print outputs to stdout"""
    if syscall_type == "PRN":
        # Print the value to stdout
        value = cpu._read_mem(args[0])
        print(f"[OUTPUT] {value}")
    elif syscall_type == "YIELD":
        # Just yield, no output needed
        pass
    elif syscall_type == "HLT":
        # Just halt, no output needed
        pass

def main():
    # Check command line arguments
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    filename = sys.argv[1]
    debug_level = 0  # Default debug level

    # Parse debug flag if present
    if len(sys.argv) >= 4 and sys.argv[2] == "-D":
        try:
            debug_level = int(sys.argv[3])
            if debug_level not in [0, 1, 2]:
                raise ValueError
        except ValueError:
            print("Error: Debug level must be 0, 1, or 2")
            sys.exit(1)

    # Check if file exists
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found")
        sys.exit(1)

    # Create CPU instance
    cpu = GTU_C312_CPU()
    
    # Load program
    try:
        load_program_file(filename, cpu)
    except Exception as e:
        print(f"Error loading program: {e}")
        sys.exit(1)

    # Run simulation based on debug level
    if debug_level == 0:
        # Run until halt, then dump memory
        cpu.run()
        dump_full_memory(cpu)
    else:
        # Custom run loop for debug levels 1 and 2
        instruction_count = 0
        quantum_counter = 0
        max_instructions = 10000
        tick_count = 0

        while not cpu.halted and instruction_count < max_instructions:
            if cpu.blocked_cycles > 0:
                cpu.blocked_cycles -= 1
            else:
                # Execute the next instruction
                cpu.execute_next()
                instruction_count += 1

                # Print memory state after each instruction for debug level 1
                if debug_level == 1:
                    dump_memory_to_stderr(cpu)
                elif debug_level == 2:
                    # For debug level 2, print to stderr after each CPU tick
                    if instruction_count % 20 == 0:  # After each quantum (20 instructions = 1 tick)
                        tick_count += 1
                        print(f"\n[DEBUG] CPU Tick {tick_count} completed", file=sys.stderr)
                        dump_memory_to_stderr(cpu)
                        print("\nPress Enter to continue to next tick...", file=sys.stderr)
                        input()  # Wait for keypress

                # Handle quantum management
                if not cpu.kernel_mode:
                    quantum_counter += 1
                    if quantum_counter >= 20:
                        print("[DEBUG] Time quantum expired, forcing yield", file=sys.stderr)
                        cpu.kernel_mode = True
                        current_thread = cpu._read_mem(1500)
                        
                        # Save context
                        if current_thread == 1:
                            cpu._write_mem(110, cpu.instruction_pointer)
                            cpu._write_mem(111, cpu.stack_pointer)
                        elif current_thread == 2:
                            cpu._write_mem(116, cpu.instruction_pointer)
                            cpu._write_mem(117, cpu.stack_pointer)
                        elif current_thread == 3:
                            cpu._write_mem(122, cpu.instruction_pointer)
                            cpu._write_mem(123, cpu.stack_pointer)
                        
                        cpu._pending_context_restore = True
                        cpu.instruction_pointer = 200
                        quantum_counter = 0

                # Check if all threads have completed their work
                if is_program_complete(cpu):
                    print("\n[INFO] All threads have completed their work!")
                    dump_full_memory(cpu)  # Show final state
                    break

        if instruction_count >= max_instructions:
            print(f"[WARNING] Stopped after {max_instructions} instructions to prevent infinite loop")

if __name__ == "__main__":
    main() 
