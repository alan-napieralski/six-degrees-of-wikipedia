# index multistream file format:  file-offset:page-id:page-title(:title-desc) -- optional
import sys
import argparse


def searchNode(node_identifier, flag):
    with open('data/page_indexes.txt', 'r') as file:
        file_script = file.read()

    for line in file_script.split('\n'):
        page_data_arr = line.split(':')

        if (flag):
            page_name = page_data_arr[2]
            if (page_name == node_identifier):
                print(f'The ID of article: "{
                      node_identifier}" is: {page_data_arr[1]}')
                return page_data_arr[1]
        else:
            page_id = page_data_arr[1]
            if (int(page_id) == node_identifier):
                print("The title of the node is: " + page_data_arr[2])
                return page_data_arr[2]
            elif (int(page_id) > node_identifier):
                print("ID of this page doesn't exist")
                return
            else:
                continue


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="the node identifier")
    parser.add_argument(
        "id", help="the id number of the page you need to find the name of")
    parser.add_argument("--name", action="store_true",
                        help="Search by name to get the id")

    args = parser.parse_args()

    if (len(sys.argv) != 2):  # script name and an argument
        print("This program takes in exactly one argument")

    searchNode(args.id, args.name)
