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
        Converts to UTF-8 bytes first to handle Unicode.
        """
        # Convert string to bytes to handle Unicode
        if isinstance(uncompressed, str):
            uncompressed_bytes = uncompressed.encode('utf-8')
        else:
            uncompressed_bytes = uncompressed
        
        w = b""
        result = []
        
        for byte_val in uncompressed_bytes:
            # Work with single-byte strings
            c = bytes([byte_val])
            wc = w + c
            
            # Check if wc is in dictionary (convert to str for key lookup)
            if self.dictionary.get(wc.decode('latin-1')) is not None:
                w = wc
            else:
                # Output code for w
                if w:
                    code = self.dictionary.get(w.decode('latin-1'))
                    if code is None:
                        raise ValueError(f"Unexpected: '{w}' not in dict")
                    result.append(code)
                # Add wc to the dictionary
                self.dictionary.put(wc.decode('latin-1'), self.dictionary_size)
                self.dictionary_size += 1
                w = c
 
        # Output the code for w
        if w:
            code = self.dictionary.get(w.decode('latin-1'))
            if code is None:
                raise ValueError(f"Final: '{w}' not in dict")
            result.append(code)
        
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
        Decompress a list of output codes to a string.
        Returns UTF-8 decoded string to handle Unicode.
        """
        result_bytes = bytearray()
        
        # Get first code
        k = compressed.pop(0)
        entry = self.dictionary.get(k)
        if entry is None:
            raise ValueError(f'Bad compressed k: {k}')
        
        w = entry
        result_bytes.extend(w.encode('latin-1'))
        
        for k in compressed:
            entry = self.dictionary.get(k)
            if entry is not None:
                pass  # Found
            elif k == self.dictionary_size:
                entry = w + w[0]
            else:
                raise ValueError(f'Bad compressed k: {k}')
            
            result_bytes.extend(entry.encode('latin-1'))
            
            # Add w+entry[0] to the dictionary
            self.dictionary.put(self.dictionary_size, w + entry[0])
            self.dictionary_size += 1
            
            w = entry
        
        # Decode bytes back to UTF-8 string
        return result_bytes.decode('utf-8')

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
