# app/core/decompressor.py

import json
import struct
from app.core.node import HuffmanNode
# IMPORT YOUR CUSTOM STRUCTURE
from app.core.structures import MinHeap

class HuffmanDecompressor:
    def __init__(self):
        pass

    def decompress(self, input_path, output_path):
        with open(input_path, 'rb') as file:
            # 1. Read Signature
            sig = file.read(2)
            if sig != b'\xCA\xFE':
                raise ValueError("Invalid file format")
            
            # 2. Read Headers
            padding_amount = struct.unpack('B', file.read(1))[0]
            header_length = struct.unpack('>I', file.read(4))[0]
            header_json = file.read(header_length)
            
            # 3. Rebuild Frequency Dictionary
            # JSON loads into a standard python dict, which is fine here
            frequency = json.loads(header_json)
            
            # 4. Rebuild the Huffman Tree (Exact same logic as Compressor)
            heap = MinHeap()
            
            # CRITICAL: Sort items to guarantee same insertion order
            for key, value in sorted(frequency.items()):
                node = HuffmanNode(key, value)
                heap.push(node)
                
            while heap.size() > 1:
                node1 = heap.pop()
                node2 = heap.pop()
                
                merged = HuffmanNode(None, node1.freq + node2.freq)
                merged.left = node1
                merged.right = node2
                
                heap.push(merged)
                
            root = heap.pop()
            
            # 5. Read Body and Decode
            bit_string = ""
            byte = file.read(1)
            while len(byte) > 0:
                byte = ord(byte)
                bits = bin(byte)[2:].rjust(8, '0')
                bit_string += bits
                byte = file.read(1)
                
            # Remove padding
            encoded_text = bit_string[:-padding_amount]
            
            # 6. Traverse Tree to Decode
            current_node = root
            decoded_text = []
            
            for bit in encoded_text:
                if bit == '0':
                    current_node = current_node.left
                else:
                    current_node = current_node.right
                    
                if current_node.char is not None:
                    decoded_text.append(current_node.char)
                    current_node = root
                    
            # 7. Write to file
            with open(output_path, 'w', encoding='utf-8') as output:
                output.write("".join(decoded_text))