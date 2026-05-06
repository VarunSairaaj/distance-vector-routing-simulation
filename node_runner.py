import sys
from node import RouterNode

def parse_neighbours(neighbours_arg):
    """
    Parse neighbours argument string into dictionary.
    Format: "node_id,host,port,cost;node_id,host,port,cost"
    Example: "B,127.0.0.1,5002,1;C,127.0.0.1,5003,2"
    """
    neighbours = {}
    if not neighbours_arg:
        return neighbours

    entries = neighbours_arg.split(";")
    for entry in entries:
        parts = entry.strip().split(",")
        if len(parts) == 4:
            node_id = parts[0]
            host = parts[1]
            port = int(parts[2])
            cost = int(parts[3])
            neighbours[node_id] = (host, port, cost)

    return neighbours

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python node_runner.py <node_id> <port> <neighbours>")
        sys.exit(1)

    node_id = sys.argv[1]
    port = int(sys.argv[2])
    neighbours_arg = sys.argv[3]

    neighbours = parse_neighbours(neighbours_arg)

    node = RouterNode(
        node_id=node_id,
        host="127.0.0.1",
        port=port,
        neighbours=neighbours
    )

    node.start()