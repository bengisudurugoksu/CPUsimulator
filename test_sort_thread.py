from gtu_c312_cpu import GTU_C312_CPU, load_program_file

def main():
    # Create the CPU instance
    cpu = GTU_C312_CPU()
    
    # Load the program from the GTU-C312 OS + all threads .txt file
    load_program_file("os_with_all_threads.txt", cpu)
    
    print("🔧 Running GTU-C312 OS with Round-Robin Scheduler...")
    print("📋 Thread 1: Bubble Sort")
    print("🔍 Thread 2: Linear Search")
    print("🔢 Thread 3: Counter")
    print("="*60)
    
    try:
        cpu.run()
    except Exception as e:
        print(f"\nExecution stopped with error: {e}")
        print("But let's see what was accomplished...")
    
    print("\n" + "="*60)
    
    # Read and print OS debug values
    os_debug_locations = [900, 1901, 1902, 1903, 904, 1904, 1905]
    print("\n=== OS SCHEDULER DEBUG OUTPUT ===")
    for addr in os_debug_locations:
        value = cpu.memory[addr]
        if value != 0:
            if addr == 1901:
                print(f"Scheduler: Running Thread 1 signal = {value}")
            elif addr == 1902:
                print(f"Scheduler: Running Thread 2 signal = {value}")
            elif addr == 1903:
                print(f"Current thread ID: {value}")
            elif addr == 1904:
                print(f"OS: Scheduler started = {value}")
            else:
                print(f"OS Debug {addr}: {value}")
    
    # Check Thread 1 (Bubble Sort) results
    print("\n=== THREAD 1: BUBBLE SORT RESULTS ===")
    
    # Thread 1 debug values
    thread1_debug = [1900, 1920, 1921, 1922, 1923]
    for addr in thread1_debug:
        value = cpu.memory[addr]
        if value != 0:
            if addr == 1900:
                print(f"Thread 1 started: {value}")
            elif addr == 1920:
                print(f"Pass 1 complete: {value}")
            elif addr == 1921:
                print(f"Pass 2 complete: {value}")
            elif addr == 1922:
                print(f"About to print results: {value}")
            elif addr == 1923:
                print(f"Sorting complete: {value}")
    
    # Check sorted values in Thread 1 data area (1001-1005)
    print("\n✅ Sorted Array (Thread 1 data area 1001-1005):")
    sorted_array = []
    for i in range(5):
        addr = 1001 + i
        value = cpu.memory[addr]
        sorted_array.append(value)
        print(f"  Array[{i}] = {value}")
    
    # Check Thread 2 (Linear Search) results
    print("\n=== THREAD 2: LINEAR SEARCH RESULTS ===")
    
    # Thread 2 debug values
    thread2_debug = [2900, 2901, 2902]
    for addr in thread2_debug:
        value = cpu.memory[addr]
        if value != 0:
            if addr == 2900:
                print(f"Thread 2 started: {value}")
            elif addr == 2901:
                print(f"Search complete: {value}")
            elif addr == 2902:
                print(f"Thread 2 finished: {value}")
    
    # Check Thread 2 input data
    print(f"\nThread 2 Input Data:")
    print(f"  N = {cpu.memory[2000]}")
    print(f"  Key = {cpu.memory[2001]}")
    search_array = []
    for i in range(cpu.memory[2000]):  # Read N elements
        addr = 2002 + i
        value = cpu.memory[addr]
        search_array.append(value)
    print(f"  Array = {search_array}")
    
    # Check Thread 2 search results
    print(f"\n🔍 Linear Search Results:")
    result_position = cpu.memory[2500]
    final_index = cpu.memory[2501]
    print(f"  Final position found = {result_position}")
    print(f"  Final index when stopped = {final_index}")
    
    if result_position == -1:
        print(f"  ❌ Key {cpu.memory[2001]} NOT found in array")
    else:
        print(f"  ✅ Key {cpu.memory[2001]} found at position {result_position}")
    
    # Show Thread 2 work area for debugging
    print(f"\n📊 Thread 2 Work Area (addresses 2500-2530):")
    cpu.dump_memory(2500, 2531)
    
    # Check Thread 3 (Counter) results
    print("\n=== THREAD 3: COUNTER RESULTS ===")
    
    # Thread 3 debug values
    thread3_debug = [3900, 3901]
    for addr in thread3_debug:
        value = cpu.memory[addr]
        if value != 0:
            if addr == 3900:
                print(f"Thread 3 started: {value}")
            elif addr == 3901:
                print(f"Thread 3 finished: {value}")
    
    # Check Thread 3 data
    print(f"\nThread 3 Input Data:")
    print(f"  MAX_COUNT = {cpu.memory[3000]}")
    print(f"  CURRENT_COUNT = {cpu.memory[3001]}")
    print(f"  Final count reached = {cpu.memory[3001]}")
    
    # Summary
    print(f"\n" + "="*60)
    print("📊 EXECUTION SUMMARY:")
    print(f"Thread 1 (Bubble Sort): Array sorted = {sorted_array}")
    if result_position != -1:
        print(f"Thread 2 (Linear Search): Key {cpu.memory[2001]} found at position {result_position}")
    else:
        print(f"Thread 2 (Linear Search): Key {cpu.memory[2001]} not found")
    print(f"Thread 3 (Counter): Counted from 1 to {cpu.memory[3001]}")
    print("🎯 Round-robin scheduling between all three threads completed!")

if __name__ == "__main__":
    main()