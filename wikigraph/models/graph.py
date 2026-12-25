"""
A Graph structure that extends python's dictionary data structure, where:
- key or node: string representation of the title of article
- edge: another dictionary with id and edges
    - id: None or int
    - edges: a list of edges connected to the node 
"""


from typing import Dict, List, Optional, TypedDict


class NodeData(TypedDict):
    id: Optional[int]
    edges: List[str]


class Graph(Dict[str, NodeData]):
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
        if node_name in self:
            for node in self:
                self.remove_edge(node, node_name)
            del self[node_name]
        else:
            print(f"Node {node_name} does not exist.")

    def remove_edge(self, pl_from: str, pl_to: str):
        if pl_from not in self:
            print(f"Node {pl_from} does not exist.")
            return

        gh = self[pl_from]["edges"]
        self[pl_from]["edges"] = [
            edge for edge in gh if edge != pl_to
        ]
