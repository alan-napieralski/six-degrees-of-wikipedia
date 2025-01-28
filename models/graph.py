from queue import Queue


class Graph:
    def __init__(self):
        # Dictionary to store the graph as an adjacency list
        self.graph = {}

    def add_node(self, node_id, node_name):
        # Add a new node with its name to the graph
        if node_id not in self.graph:
            self.graph[node_id] = {"name": node_name, "edges": []}
        else:
            print(f"Node {node_id} already exists.")

    def add_edge(self, pl_from, pl_target_id):
        # Add an edge from one node to another
        if pl_from not in self.graph or pl_target_id not in self.graph:
            print("Both nodes must exist to create an edge.")
            return
        self.graph[pl_from]["edges"].append((pl_target_id))

    def remove_node(self, node_id):
        # Remove a node and all edges connected to it
        if node_id in self.graph:
            # Remove all edges to the node
            for node in self.graph:
                self.remove_edge(node, node_id)
            # Remove the node itself
            del self.graph[node_id]
        else:
            print(f"Node {node_id} does not exist.")

    def remove_edge(self, pl_from, pl_to):
        # Remove a specific edge
        if pl_from in self.graph:
            self.graph[pl_from]["edges"] = [
                edge for edge in self.graph[pl_from]["edges"] if edge[0] != pl_to
            ]
        else:
            print(f"Node {pl_from} does not exist.")

    def get_neighbors(self, node_id):
        # Get the neighbors of a given node
        if node_id in self.graph:
            return self.graph[node_id]["edges"]
        else:
            print(f"Node {node_id} does not exist.")
            return []

    def bfs(self, start_node, end_node):
        if (start_node not in self.graph or end_node not in self.graph):
            print("Start and/or End node do not exist")
            return

        visited = set()
        queue = Queue()

        queue.enqueue(start_node)

        while (queue.size() > 0):
            v = queue.dequeue()
            if (v not in visited):
                visited.add(v)
                for node in self.get_neighbors(v):
                    queue.enqueue(node)


def main():
    # Create a Graph instance
    g = Graph()

    g.add_node(1, "john")
    g.add_node(2, "john")
    g.add_node(3, "john")
    g.add_node(0, "john")
    g.add_node(4, "john")
    # Add edges to the graph
    g.add_edge(0, 1)
    g.add_edge(0, 2)
    g.add_edge(1, 3)
    g.add_edge(1, 4)
    g.add_edge(2, 4)

    # Test BFS from node 0 to node 4
    print("Testing BFS from node 0 to node 4:")
    g.bfs(0, 4)

    # Test BFS from node 3 to node 0
    print("\nTesting BFS from node 3 to node 0:")
    g.bfs(3, 0)

    # Test BFS with a non-existent end node
    print("\nTesting BFS from node 0 to non-existent node 5:")
    g.bfs(0, 5)


if __name__ == "__main__":
    main()
