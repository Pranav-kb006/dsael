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

    def remove(self, key):
        index = self._hash(key)
        chain = self.buckets[index]
        for i, (k, v) in enumerate(chain):
            if k == key:
                del chain[i]
                self.size -= 1
                return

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


# --- NEW: Doubly Linked List for LRU Cache ---
class Node:
    def __init__(self, key, val):
        self.key = key
        self.val = val
        self.prev = None
        self.next = None

class DoublyLinkedList:
    def __init__(self):
        self.head = Node(None, None) # Sentinel nodes
        self.tail = Node(None, None)
        self.head.next = self.tail
        self.tail.prev = self.head
        self.size = 0

    def add_to_front(self, node):
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node
        self.size += 1

    def remove_node(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev
        self.size -= 1

    def remove_last(self):
        if self.size == 0:
            return None
        last_node = self.tail.prev
        self.remove_node(last_node)
        return last_node

# --- NEW: LRU Cache Implementation ---
class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        # REFATOR: Use custom HashMap instead of built-in dict
        self.map = HashMap() 
        self.dll = DoublyLinkedList()

    def get(self, key):
        node = self.map.get(key)
        if node is not None:
            self.dll.remove_node(node)
            self.dll.add_to_front(node)
            return node.val
        return None

    def put(self, key, value):
        node = self.map.get(key)
        if node is not None:
            self.dll.remove_node(node)
            self.dll.add_to_front(node)
            node.val = value
        else:
            new_node = Node(key, value)
            self.map.put(key, new_node)
            self.dll.add_to_front(new_node)
            if self.dll.size > self.capacity:
                removed_node = self.dll.remove_last()
                if removed_node:
                    if self.map.get(removed_node.key) is not None:
                        self.map.remove(removed_node.key)

    def get_recent_items(self):
        """Returns a list of values (filenames) from most recent to least."""
        items = []
        current = self.dll.head.next
        while current != self.dll.tail:
            items.append(current.val)
            current = current.next
        return items