from models.graph import Graph
from models.queue import Queue


def print_matrix(matrix: list[list[int]]):
    print('')
    print('Adjacency Matrix:')
    for row in matrix:
        print(row)


def fetch_all_matrixes():
    base_name = "graph_data_"
    extension = '.pkl'

    error = None
    count = 1

    matrix_list = []
    while not error:
        try:
            graph_tuple = Graph.deserialise_graph(
                base_name + str(count) + extension)

            matrix_list.append(graph_tuple)
            count += 1

        except FileNotFoundError:
            error = True
            continue

        except Exception as e:
            print('Error trying to deserialise the file.')
            print('')
            print(f'Error Message: {e}')
            return

    return matrix_list


def connect_matrixes(self):
    node_index = {}
    unified_key_list = []
    matrix_tuples = self.fetch_all_matrixes()
    mapped_nodes: dict[str, List] = {}

    if matrix_tuples is None:
        print('Error: Failed to connect the matrixes')
        return None, None

    for tpl in matrix_tuples:
        # constructing key list
        key_list, matrix = tpl

        new_entries = {key: len(unified_key_list) + index
                       for index, key in enumerate(key_list) if key not in node_index}
        node_index.update(new_entries)
        unified_key_list.extend(new_entries.keys())

        # create a mapping from keylist to matrix from each matrix
        if len(new_entries) > 0:
            for index, row in enumerate(matrix):
                key_index = next(
                    (idx for idx, value in enumerate(row) if value == 1), None)

                if key_index is not None:
                    val_from = key_list[index]
                    val_to = key_list[key_index]

                    mapped_nodes.setdefault(val_from, []).append(val_to)

    # constructing the full matrix
    new_matrix = [[0] * len(unified_key_list)
                  for _ in range(len(unified_key_list))]
    for row_idx, row in enumerate(new_matrix):
        from_title = unified_key_list[row_idx]
        for el_idx, _ in enumerate(row):
            to_title = unified_key_list[el_idx]
            node_list = mapped_nodes.get(from_title)
            if node_list is not None and to_title in node_list:
                new_matrix[row_idx][el_idx] = 1

    self.print_matrix(new_matrix)

    return unified_key_list, new_matrix
