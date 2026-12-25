"""
Library of matrix manipulation functions that involve adjacency matrixes, graphs, serialisation and other manipulation, caching and/or analysis of the data
"""
import os
import pickle

from typing import List, Tuple, Union
from wikigraph.models.graph import Graph

Matrix = list[list[int]]

folder_path = ('output_data/')

if not os.path.exists(folder_path):
    print(f"Creating folder: {folder_path}")
    os.makedirs(folder_path)
else:
    print(f"Folder already exists: {folder_path}")


def graph_to_adjacency_matrix(graph: dict) -> Tuple[list, Matrix]:
    nodes = list(graph.keys())
    size = len(nodes)

    # crate a mapping from node to index
    node_index = {node: i for i, node in enumerate(nodes)}

    matrix = [[0] * size for _ in range(size)]

    for node, edges in graph.items():
        x_idx = node_index.get(node)

        if x_idx is None:
            continue

        for edge in edges['edges']:
            y_idx = node_index.get(edge)
            if y_idx is not None:
                matrix[x_idx][y_idx] = 1

    print_matrix(matrix)

    return nodes, matrix


def build_graph(key_list: list, matrix: Matrix) -> dict:
    new_graph = Graph()

    for key in key_list:
        new_graph.add_node(key)

    for i in range(len(key_list)):
        for j in range(len(key_list)):
            if matrix[i][j] != 0:
                new_graph.add_edge(key_list[i], key_list[j])

    return new_graph


def print_matrix(matrix: Matrix):
    print('')
    print('Adjacency Matrix:')
    print('')
    for row in matrix:
        print(row)


def fetch_all_matrixes() -> Union[list[Tuple], None]:
    base_name = "graph_data_"
    extension = '.pkl'

    error = None
    count = 1

    matrix_list = []
    while not error:
        try:
            file_name = base_name + str(count) + extension
            graph_tuple = deserialise_graph(file_name)

            matrix_list.append(graph_tuple)
            count += 1

        except FileNotFoundError:
            error = True
            continue

        except Exception as e:
            print('Error trying to deserialise the file.')
            print('')
            print(f'Error Message: {e}')
            return None

    return matrix_list


def serialise_graph(key_list: list, matrix: Matrix):
    num_files = 0
    for filename in os.listdir(folder_path):
        full_path = os.path.join(folder_path, filename)
        if os.path.isfile(full_path):
            num_files += 1

    file_path = os.path.join(folder_path, f"graph_data_{num_files}.pkl")
    print(f"Saving graph to: {file_path}")
    try:
        with open(file_path, 'wb') as f:
            pickle.dump((key_list, matrix), f)
        print("Graph serialized successfully!")
    except Exception as e:
        print(f"Error writing file: {e}")


def deserialise_graph(file_name: str):
    print('Deserialising...')
    with open(f'{folder_path}{file_name}', 'rb') as f:
        key_list, matrix = pickle.load(f)
    return key_list, matrix


def connect_matrixes() -> Tuple[Union[list, None], Union[Matrix, None]]:
    node_index = {}
    unified_key_list = []
    matrix_tuples = fetch_all_matrixes()
    mapped_nodes: dict[str, List] = {}

    if matrix_tuples is None:
        print('Error: Failed to connect the matrixes')
        return None, None

    for tpl in matrix_tuples:
        key_list, matrix = tpl

        # track new nodes and their positions in the unified list
        new_entries = {key: len(unified_key_list) + index
                       for index, key in enumerate(key_list) if key not in node_index}
        node_index.update(new_entries)
        unified_key_list.extend(new_entries.keys())

        # transform matrix connections into an adjacency map
        if len(new_entries) > 0:
            for index, row in enumerate(matrix):
                # find the first connection in this row
                key_index = next(
                    (idx for idx, value in enumerate(row) if value == 1), None)
                if key_index is not None:
                    val_from = key_list[index]
                    val_to = key_list[key_index]
                    mapped_nodes.setdefault(val_from, []).append(val_to)

    # Construct an empty adjacency matrix from all matrices
    new_matrix = [[0] * len(unified_key_list)
                  for _ in range(len(unified_key_list))]

    # populate using the adjacency map
    for source_idx, matrix_row in enumerate(new_matrix):
        source_node = unified_key_list[source_idx]

        for target_idx, _ in enumerate(matrix_row):
            target_node = unified_key_list[target_idx]
            connected_targets = mapped_nodes.get(source_node)

            # if the source connects to this target, mark it in the matrix with a 1
            if connected_targets is not None and target_node in connected_targets:
                new_matrix[source_idx][target_idx] = 1

    print_matrix(new_matrix)
    return unified_key_list, new_matrix
