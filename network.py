import subprocess
import sys
import time

# Network topology:
#
#   A ---1--- B ---2--- C
#              |
#              3
#              |
#              D
#
# Node A: port 5001
# Node B: port 5002
# Node C: port 5003
# Node D: port 5004

def launch_node(node_id, port, neighbours_arg):
    """Launch a router node as a separate process"""
    cmd = [sys.executable, "node_runner.py", node_id, str(port), neighbours_arg]
    process = subprocess.Popen(cmd, creationflags=subprocess.CREATE_NEW_CONSOLE)
    return process

if __name__ == "__main__":
    print("=" * 50)
    print("  Distance Vector Routing Simulation")
    print("  Network Topology:")
    print("  A ---1--- B ---2--- C")
    print("             |")
    print("             3")
    print("             |")
    print("             D")
    print("=" * 50)
    print("\nLaunching all nodes...\n")

    # Format: node_id,host,port,cost;node_id,host,port,cost
    processes = []

    # Node A - neighbours: B (cost 1)
    p1 = launch_node("A", 5001, "B,127.0.0.1,5002,1")
    processes.append(p1)
    time.sleep(0.5)

    # Node B - neighbours: A (cost 1), C (cost 2), D (cost 3)
    p2 = launch_node("B", 5002, "A,127.0.0.1,5001,1;C,127.0.0.1,5003,2;D,127.0.0.1,5004,3")
    processes.append(p2)
    time.sleep(0.5)

    # Node C - neighbours: B (cost 2)
    p3 = launch_node("C", 5003, "B,127.0.0.1,5002,2")
    processes.append(p3)
    time.sleep(0.5)

    # Node D - neighbours: B (cost 3)
    p4 = launch_node("D", 5004, "B,127.0.0.1,5002,3")
    processes.append(p4)
    time.sleep(0.5)

    print("\nAll nodes launched! Check the individual node windows.")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down all nodes...")
        for p in processes:
            p.terminate()
        print("Done.")