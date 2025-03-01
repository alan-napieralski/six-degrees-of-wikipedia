from testing.multi_search import run_test
from utils.matrix_manipulation import connect_matrixes
from utils.print_first_lines import print_first_n_lines
from utils.split_file import split_insert_statements
from utils.category_classification import
import os

if __name__ == "__main__":

    input_file = os.path.abspath("data/enwiki-latest-category.sql")
    output_dir = os.path.abspath(".")

    split_insert_statements(input_file, output_dir)

    # num_of_successful_runs = 20
    # count = 0
    #
    # while (count < num_of_successful_runs):
    #     print('')
    #     print(f'Run {count}')
    #     print('')
    #     print('')
    #     if run_test():
    #         count += 1
    #         connect_matrixes()
