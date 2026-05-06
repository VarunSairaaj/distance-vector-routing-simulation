import socket
import threading
import json
import time

class RouterNode:
    def __init__(self, node_id, host, port, neighbours):
        self.node_id = node_id
        self.host = host
        self.port = port
        self.neighbours = neighbours  # {neighbour_id: (host, port, cost)}

        # Routing table: {destination: (cost, next_hop)}
        self.routing_table = {node_id: (0, node_id)}
        for neighbour_id, (n_host, n_port, cost) in neighbours.items():
            self.routing_table[neighbour_id] = (cost, neighbour_id)

        self.lock = threading.Lock()
        self.running = True

    def print_routing_table(self):
        print(f"\n[Node {self.node_id}] Routing Table:")
        print(f"{'Destination':<15} {'Cost':<10} {'Next Hop':<10}")
        print("-" * 35)
        for dest, (cost, next_hop) in sorted(self.routing_table.items()):
            print(f"{dest:<15} {cost:<10} {next_hop:<10}")
        print()

    def get_routing_table_message(self):
        # Prepare routing table to send to neighbours
        table = {dest: cost for dest, (cost, _) in self.routing_table.items()}
        message = {
            "from": self.node_id,
            "table": table
        }
        return json.dumps(message).encode()

    def update_routing_table(self, from_node, received_table):
        updated = False
        neighbour_cost = self.neighbours[from_node][2]

        with self.lock:
            for dest, cost in received_table.items():
                new_cost = neighbour_cost + cost
                if dest not in self.routing_table or new_cost < self.routing_table[dest][0]:
                    self.routing_table[dest] = (new_cost, from_node)
                    updated = True

        if updated:
            print(f"[Node {self.node_id}] Routing table updated after receiving from Node {from_node}")
            self.print_routing_table()

        return updated

    def listen(self):
        # UDP socket to receive routing updates
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((self.host, self.port))
        sock.settimeout(1.0)
        print(f"[Node {self.node_id}] Listening on {self.host}:{self.port}")

        while self.running:
            try:
                data, addr = sock.recvfrom(4096)
                message = json.loads(data.decode())
                from_node = message["from"]
                received_table = message["table"]
                print(f"[Node {self.node_id}] Received update from Node {from_node}")
                self.update_routing_table(from_node, received_table)
            except socket.timeout:
                continue
            except Exception as e:
                print(f"[Node {self.node_id}] Error receiving: {e}")

        sock.close()

    def send_updates(self):
        # Send routing table to all neighbours every 5 seconds
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        while self.running:
            for neighbour_id, (n_host, n_port, cost) in self.neighbours.items():
                try:
                    message = self.get_routing_table_message()
                    sock.sendto(message, (n_host, n_port))
                    print(f"[Node {self.node_id}] Sent update to Node {neighbour_id}")
                except Exception as e:
                    print(f"[Node {self.node_id}] Error sending to {neighbour_id}: {e}")
            time.sleep(5)

        sock.close()

    def start(self):
        print(f"\n[Node {self.node_id}] Starting...")
        self.print_routing_table()

        listen_thread = threading.Thread(target=self.listen, daemon=True)
        send_thread = threading.Thread(target=self.send_updates, daemon=True)

        listen_thread.start()
        send_thread.start()

        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n[Node {self.node_id}] Shutting down...")
            self.running = False