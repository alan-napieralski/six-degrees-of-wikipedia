from testing.multi_search import run_test
from utils.matrix_manipulation import connect_matrixes
from utils.distance_analysis import main


def main_algorithm():
    num_of_successful_runs = 20
    count = 0

    while (count < num_of_successful_runs):
        print('')
        print(f'Run {count}')
        print('')
        print('')
        if run_test():
            count += 1
            connect_matrixes()


def category_classification():
    run_test()


def distance_analysis():
    main()


if __name__ == "__main__":
    run_test()
