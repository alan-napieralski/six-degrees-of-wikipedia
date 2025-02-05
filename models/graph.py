from models.queue import Queue


class Graph:
    def __init__(self):
        # Dictionary to store the graph as an adjacency list
        self.graph = {}

    def add_node(self, node_name):
        # Add a new node with its name to the graph
        if node_name not in self.graph:
            self.graph[node_name] = {"id": None, "edges": []}
        else:
            print(f"Node '{node_name}' already exists.")

    def add_edge(self, pl_from, edge):
        # Add an edge from one node to another
        if pl_from not in self.graph or edge not in self.graph:
            print("Both nodes must exist to create an edge.")
            return
        self.graph[pl_from]["edges"].append((edge))

    def set_edges(self, pl_from, edges):
        # Add an edge from one node to another
        if pl_from not in self.graph:
            print("Both nodes must exist to create an edge.")
            return

        self.graph[pl_from]["edges"] = edges

    def remove_node(self, node_name):
        # Remove a node and all edges connected to it
        if node_name in self.graph:
            # Remove all edges to the node
            for node in self.graph:
                self.remove_edge(node, node_name)
            # Remove the node itself
            del self.graph[node_name]
        else:
            print(f"Node {node_name} does not exist.")

    def remove_edge(self, pl_from, pl_to):
        # Remove a specific edge
        if pl_from in self.graph:
            self.graph[pl_from]["edges"] = [
                edge for edge in self.graph[pl_from]["edges"] if edge[0] != pl_to
            ]
        else:
            print(f"Node {pl_from} does not exist.")

    def get_neighbors(self, node_name):
        # Get the neighbors of a given node
        if node_name in self.graph:
            return self.graph[node_name]["edges"]
        else:
            print(f"Node {node_name} does not exist.")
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

        return queue
