"""

Custom queue implementation for BFS traversal

This Queue class implements a First-In-First-Out (FIFO) data structure using the deque
from Python's collections module, providing O(1) complexity for append and popleft operations

The class specifically designed for storing tuples of (page, path)
where 'page' represents the current node and 'path' tracks the route taken

"""

from collections import deque
from typing import Deque, Tuple, List, TypeVar, Generic

T = TypeVar('T')


class Queue(Generic[T]):
    def __init__(self) -> None:
        self.queue: Deque[Tuple[T, List[str]]] = deque()

    def enqueue(self, item: Tuple[T, List[str]]) -> None:
        self.queue.append(item)

    def dequeue(self) -> Tuple[T, List[str]]:
        if not self.is_empty():
            return self.queue.popleft()
        else:
            raise IndexError("Attempted a dequeue from an empty queue")

    def is_empty(self) -> bool:
        return len(self.queue) == 0

    def size(self) -> int:
        return len(self.queue)

    def indexOf(self, item: T) -> int:
        # Search for the item (only page part of tuple) and return its index
        for i, (page, _) in enumerate(self.queue):
            if page == item:
                return i
        return -1

    def index(self, idx: int) -> Tuple[T, List[str]]:
        # Returns the tuple at index idx
        return self.queue[idx]

    def print_queue_as_route(self) -> None:
        routes = [" -> ".join(path) for _, path in self.queue]
        print(" -> ".join(routes))
        print("")
