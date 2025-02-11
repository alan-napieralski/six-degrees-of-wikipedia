from os.path import basename
from models.queue import Queue

import pickle

import os

folder_path = ('output_data/')

if not os.path.exists(folder_path):
    print(f"Creating folder: {folder_path}")  # Debugging print
    os.makedirs(folder_path)
else:
    print(f"Folder already exists: {folder_path}")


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

    def graph_to_adjacency_matrix(self, graph_number):
        nodes = list(self.graph.keys())
        size = len(nodes)

        # crate a mapping from node to index
        node_index = {node: i for i, node in enumerate(nodes)}

        matrix = [[0] * size for _ in range(size)]

        for node, edges_dict in self.graph.items():
            x_idx = node_index.get(node)

            if x_idx is None:
                continue

            for edge in edges_dict['edges']:
                y_idx = node_index.get(edge)
                if y_idx is not None:
                    matrix[x_idx][y_idx] = 1

        self.serialise_graph(nodes, matrix)
        key_list, dmatrix = self.deserialise_graph(
            f'graph_data_{graph_number}.pkl')

        self.print_matrix(dmatrix)
        print(f'Key list: {key_list}')
        return matrix

    def build_graph(self, key_list, matrix):
        new_graph = Graph()

        for key in key_list:
            new_graph.add_node(key)

        for i in range(len(key_list)):
            for j in range(len(key_list)):
                if matrix[i][j] != 0:
                    new_graph.add_edge(key_list[i], key_list[j])

        return new_graph

    def print_matrix(self, matrix):
        print('')
        print('Adjacency Matrix:')
        for row in matrix:
            print(row)

    def fetch_all_matrixes(self):
        base_name = "graph_data_"
        extension = '.pkl'

        error = None
        count = 1

        graph_list = []
        while not error:
            try:
                graph_tuple = self.deserialise_graph(
                    base_name + str(count) + extension)

                graph_list.append(graph_tuple)

            except FileNotFoundError:
                error = True

            except Exception as e:
                print('Error trying to deserialise the file.')
                print('')
                print(f'Error Message: {e}')
                return

        return graph_list

    def connect_matrixes(self):
        matrixes = self.fetch_all_matrixes()  # list of tuples

        if matrixes is None:
            print('Error: Failed to connect the matrixes')
            return

        for matrix_tuple in matrixes:
            key_list, matrix = matrix_tuple

    def serialise_graph(self, key_list, matrix):

        num_files = len([f for f in os.listdir(folder_path)
                        if os.path.isfile(os.path.join(folder_path, f))])

        file_path = os.path.join(folder_path, f"graph_data_{num_files}.pkl")
        print(f"Saving graph to: {file_path}")
        try:
            with open(file_path, 'wb') as f:
                pickle.dump((key_list, matrix), f)
            print("Graph serialized successfully!")  # Debug print
        except Exception as e:
            print(f"Error writing file: {e}")

    def deserialise_graph(self, file_name):
        print('Deserialising...')
        with open(f'{folder_path}{file_name}', 'rb') as f:
            key_list, matrix = pickle.load(f)
        return key_list, matrix
