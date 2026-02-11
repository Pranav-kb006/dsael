# app/core/structures.py

class MinHeap:
    """
    A custom implementation of a Min-Priority Queue (Min-Heap).
    Built from scratch using a dynamic array.
    """
    def __init__(self):
        self.heap = []

    def push(self, item):
        """Adds an item to the heap and bubbles it up."""
        self.heap.append(item)
        self._bubble_up(len(self.heap) - 1)

    def pop(self):
        """Removes and returns the smallest item."""
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()

        smallest = self.heap[0]
        self.heap[0] = self.heap.pop() # Move last to root
        self._bubble_down(0)           # Fix order
        return smallest

    def size(self):
        return len(self.heap)

    def _bubble_up(self, index):
        parent_index = (index - 1) // 2
        if index > 0 and self.heap[index] < self.heap[parent_index]:
            self.heap[index], self.heap[parent_index] = self.heap[parent_index], self.heap[index]
            self._bubble_up(parent_index)

    def _bubble_down(self, index):
        smallest = index
        left = 2 * index + 1
        right = 2 * index + 2

        if left < len(self.heap) and self.heap[left] < self.heap[smallest]:
            smallest = left
        if right < len(self.heap) and self.heap[right] < self.heap[smallest]:
            smallest = right

        if smallest != index:
            self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
            self._bubble_down(smallest)


class HashMap:
    """
    A custom implementation of a Hash Map.
    Uses 'Chaining' (Linked Lists) to handle collisions.
    """
    def __init__(self, capacity=1024):
        self.capacity = capacity
        self.size = 0
        self.buckets = [[] for _ in range(self.capacity)]

    def _hash(self, key):
        return hash(key) % self.capacity

    def put(self, key, value):
        index = self._hash(key)
        chain = self.buckets[index]
        for i, (k, v) in enumerate(chain):
            if k == key:
                chain[i] = (key, value)
                return
        chain.append((key, value))
        self.size += 1

    def get(self, key):
        index = self._hash(key)
        chain = self.buckets[index]
        for k, v in chain:
            if k == key:
                return v
        return None

    def items(self):
        all_items = []
        for chain in self.buckets:
            for item in chain:
                all_items.append(item)
        return all_items
    
    def to_builtin_dict(self):
        """Helper to convert to standard dict for saving to JSON file."""
        result = {}
        for k, v in self.items():
            result[k] = v
        return result