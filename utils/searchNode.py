# index multistream file format:  file-offset:page-id:page-title(:title-desc) -- optional


def searchNode(nodeID: int):
    with open('page_indexes.txt', 'r') as file:
        file_script = file.read()

    for line in file_script.split('\n'):
        page_data_arr = line.split(':')

        if (len(page_data_arr) != 3 and len(page_data_arr) != 4):
            print(len(page_data_arr))
            print(page_data_arr)
            print("Error: The format of the file is incorrect")
            return

        page_id = page_data_arr[1]

        if (int(page_id) == nodeID):
            print(page_data_arr[2])
            return page_data_arr[2]
        elif (int(page_id) > nodeID):
            print("ID of this page doesn't exist")
            return
        else:
            continue


searchNode(1135)
