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
        # Search for the item (only page part of tuple) in queue and return its index
        for i, (page, _) in enumerate(self.queue):
            if page == item:
                return i
        return -1

    def index(self, idx):
        # Returns the tuple at index idx (returns page, path)
        return self.queue[idx]

    def print_queue_as_route(self):
        # Extract paths from each tuple and print as a route
        routes = [" -> ".join(path) for _, path in self.queue]
        print(" -> ".join(routes))
        print()
