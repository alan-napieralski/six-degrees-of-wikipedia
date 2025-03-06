import sys


def print_first_n_lines(file_path, n):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        for i, line in enumerate(file):
            if i >= n:
                break
            # Print each line without trailing newlines or spaces
            print(line.strip())


if __name__ == "__main__":
    if (len(sys.argv) != 3):  # script name and two arguments
        print("This program takes in two arguments: filepath, number of lines to print out")

    file_path = sys.argv[1]
    line_limit = int(sys.argv[2])

    print_first_n_lines(file_path, line_limit)
