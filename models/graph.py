"""
A Graph structure that has a python dictionary as a centre variable which represents the network, where:
- key or node: string representation of the title of article
- edge: another dictionary with id and edges
    - id: None or int
    - edges: a list of edges connected to the node 
"""


class Graph(dict):
    def __init__(self):
        super().__init__()

    def add_node(self, node_name: str):
        if node_name not in self:
            self[node_name] = {"id": None, "edges": []}
        else:
            print(f"Node '{node_name}' already exists.")

    def add_edge(self, pl_from: str, edge: str):
        if pl_from not in self or edge not in self:
            print("Both nodes must exist to create an edge.")
            return

        self[pl_from].setdefault("edges", []).append(edge)

    def remove_node(self, node_name: str):
        # Remove a node and all edges connected to it
        if node_name in self:
            # Remove all edges to the node
            for node in self:
                self.remove_edge(node, node_name)
            # Remove the node itself
            del self[node_name]
        else:
            print(f"Node {node_name} does not exist.")

    def remove_edge(self, pl_from: str, pl_to: str):
        # Remove a specific edge
        gh = self[pl_from]["edges"]
        if gh is None:
            print(f"Node {pl_from} does not exist.")
            return

        self[pl_from]["edges"] = [
            edge for edge in gh if edge[0] != pl_to
        ]
