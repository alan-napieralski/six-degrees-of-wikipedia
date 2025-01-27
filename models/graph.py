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

    def bfs(self, start_node):
        # Breadth-First Search (BFS)
        if start_node not in self.graph:
            print(f"Node {start_node} does not exist.")
            return

        visited = set()
        queue = [start_node]
        result = []

        while queue:
            current = queue.pop(0)
            if current not in visited:
                visited.add(current)
                result.append(current)
                neighbors = [edge[0] for edge in self.graph[current]["edges"]]
                queue.extend(neighbors)

        return result

    def dfs(self, start_node):
        # Depth-First Search (DFS)
        if start_node not in self.graph:
            print(f"Node {start_node} does not exist.")
            return

        visited = set()
        stack = [start_node]
        result = []

        while stack:
            current = stack.pop()
            if current not in visited:
                visited.add(current)
                result.append(current)
                neighbors = [edge[0] for edge in self.graph[current]["edges"]]
                stack.extend(neighbors)

        return result
