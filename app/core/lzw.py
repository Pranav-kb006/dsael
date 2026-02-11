# app/core/lzw.py
import struct
import os
from app.core.structures import HashMap

class LZWCompressor:
    def __init__(self):
        self.dictionary_size = 256
        # REFATOR: Use custom HashMap instead of built-in dict
        self.dictionary = HashMap()
        for i in range(self.dictionary_size):
            self.dictionary.put(chr(i), i)

    def compress(self, uncompressed):
        """
        Compress a string to a list of output symbols.
        """
        w = ""
        result = []
        for c in uncompressed:
            wc = w + c
            if self.dictionary.get(wc) is not None:
                w = wc
            else:
                result.append(self.dictionary.get(w))
                # Add wc to the dictionary.
                self.dictionary.put(wc, self.dictionary_size)
                self.dictionary_size += 1
                w = c
 
        # Output the code for w.
        if w:
            result.append(self.dictionary.get(w))
        
        return result

    def compress_to_file(self, text, output_path):
        compressed = self.compress(text)
        with open(output_path, 'wb') as output:
            for code in compressed:
                output.write(struct.pack('>H', code))
        return output_path

class LZWDecompressor:
    def __init__(self):
        self.dictionary_size = 256
        # REFATOR: Use custom HashMap instead of built-in dict
        self.dictionary = HashMap()
        for i in range(self.dictionary_size):
            self.dictionary.put(i, chr(i))

    def decompress(self, compressed):
        """
        Decompress a list of output ks to a string.
        """
        from io import StringIO
        result = StringIO()
        
        w = chr(compressed.pop(0))
        result.write(w)
        
        for k in compressed:
            entry = self.dictionary.get(k)
            if entry is not None:
                pass # Found
            elif k == self.dictionary_size:
                entry = w + w[0]
            else:
                raise ValueError('Bad compressed k: %s' % k)
            
            result.write(entry)
            
            # Add w+entry[0] to the dictionary.
            self.dictionary.put(self.dictionary_size, w + entry[0])
            self.dictionary_size += 1
            
            w = entry
            
        return result.getvalue()

    def decompress_from_file(self, input_path, output_path):
        compressed_data = []
        with open(input_path, 'rb') as file:
            while True:
                bytes_read = file.read(2)
                if not bytes_read:
                    break
                compressed_data.append(struct.unpack('>H', bytes_read)[0])
        
        decompressed_text = self.decompress(compressed_data)
        
        with open(output_path, 'w', encoding='utf-8') as output:
            output.write(decompressed_text)
        
        return output_path
