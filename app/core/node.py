# app/core/node.py

class HuffmanNode:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        """
        Comparison logic for the Min-Heap.
        Crucial Fix: If frequencies are equal, compare characters.
        This ensures the tree is built exactly the same way every time.
        """
        # 1. Primary Sort: Frequency
        if self.freq != other.freq:
            return self.freq < other.freq
        
        # 2. Secondary Sort: Character (Tie-Breaker)
        # Internal nodes (char=None) come before Leaf nodes
        if self.char is None and other.char is not None:
            return True
        if self.char is not None and other.char is None:
            return False
        
        # If both are internal nodes (None), they are equal
        if self.char is None and other.char is None:
            return False
            
        # If both are characters, sort alphabetically
        return self.char < other.char