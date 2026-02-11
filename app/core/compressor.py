# app/core/compressor.py

import os
import json
import struct
from app.core.node import HuffmanNode
from app.core.utils import pad_encoded_text
# IMPORT YOUR CUSTOM STRUCTURES
from app.core.structures import MinHeap, HashMap

class HuffmanCompressor:
    def __init__(self):
        self.heap = MinHeap()     # Custom Heap
        self.codes = HashMap()    # Custom Map
        self.reverse_mapping = HashMap()

    def make_frequency_dict(self, text):
        frequency = HashMap()     # Custom Map
        for character in text:
            current_count = frequency.get(character)
            if current_count is None:
                frequency.put(character, 1)
            else:
                frequency.put(character, current_count + 1)
        return frequency

    def make_heap(self, frequency):
        # --- FIXED: Sort items to ensure deterministic order ---
        # frequency.items() returns a list of (key, value) tuples
        for key, value in sorted(frequency.items()):
            node = HuffmanNode(key, value)
            self.heap.push(node)

    def merge_nodes(self):
        while self.heap.size() > 1:
            node1 = self.heap.pop() # Custom Pop
            node2 = self.heap.pop()

            merged = HuffmanNode(None, node1.freq + node2.freq)
            merged.left = node1
            merged.right = node2

            self.heap.push(merged)

    def make_codes_helper(self, root, current_code):
        if root is None:
            return
        if root.char is not None:
            self.codes.put(root.char, current_code)
            self.reverse_mapping.put(current_code, root.char)
            return
        self.make_codes_helper(root.left, current_code + "0")
        self.make_codes_helper(root.right, current_code + "1")

    def make_codes(self):
        root = self.heap.pop()
        self.make_codes_helper(root, "")

    def get_encoded_text(self, text):
        encoded_text = ""
        for char in text:
            encoded_text += self.codes.get(char)
        return encoded_text

    def get_byte_array(self, padded_encoded_text):
        if len(padded_encoded_text) % 8 != 0:
            print("Padding error")
            exit(0)
        b = bytearray()
        for i in range(0, len(padded_encoded_text), 8):
            byte = padded_encoded_text[i:i+8]
            b.append(int(byte, 2))
        return b

    def compress(self, input_path, output_path):
        with open(input_path, 'r', encoding='utf-8') as file:
            text = file.read()
            text = text.rstrip()

        frequency = self.make_frequency_dict(text)
        self.make_heap(frequency)
        self.merge_nodes()
        self.make_codes()

        encoded_text = self.get_encoded_text(text)
        padded_encoded_text, padding_amount = pad_encoded_text(encoded_text)
        byte_array = self.get_byte_array(padded_encoded_text)

        # Convert Custom HashMap to dict just for JSON saving
        header_json = json.dumps(frequency.to_builtin_dict()).encode('utf-8')
        header_length = len(header_json)

        with open(output_path, 'wb') as output:
            output.write(b'\xCA\xFE') 
            output.write(struct.pack('B', padding_amount))
            output.write(struct.pack('>I', header_length))
            output.write(header_json)
            output.write(bytes(byte_array))

        return output_path