from collections import deque


class Queue:
    def __init__(self):
        self.queue = deque()

    def enqueue(self, item):
        self.queue.append(item)

    def dequeue(self):
        if not self.is_empty():
            return self.queue.popleft()
        else:
            raise IndexError("Attempted a dequeue from an empty queue")

    def is_empty(self):
        return len(self.queue) == 0

    def size(self):
        return len(self.queue)

    def indexOf(self, item):
        return self.queue.index(item)

    def index(self, idx):
        return self.queue.index(idx)

    def print_queue_as_route(self):
        for index, item in enumerate(self.queue):
            print(item)
            if index != len(self.queue) - 1:  # last item in the queue
                print(" -> ")
        print()
