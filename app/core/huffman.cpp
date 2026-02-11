#include <iostream>
#include <fstream>
#include <string>
#include <vector>

using namespace std;

// --- 1. CUSTOM DATA STRUCTURE: MIN-HEAP ---
struct Node {
    char ch;
    int freq;
    Node *left, *right;

    Node(char c, int f) : ch(c), freq(f), left(nullptr), right(nullptr) {}
};

class MinHeap {
private:
    vector<Node*> heap;

    void bubbleUp(int index) {
        if (index == 0) return;
        int parent = (index - 1) / 2;
        if (heap[index]->freq < heap[parent]->freq) {
            swap(heap[index], heap[parent]);
            bubbleUp(parent);
        }
    }

    void bubbleDown(int index) {
        int smallest = index;
        int left = 2 * index + 1;
        int right = 2 * index + 2;

        if (left < heap.size() && heap[left]->freq < heap[smallest]->freq)
            smallest = left;
        if (right < heap.size() && heap[right]->freq < heap[smallest]->freq)
            smallest = right;

        if (smallest != index) {
            swap(heap[index], heap[smallest]);
            bubbleDown(smallest);
        }
    }

public:
    void push(Node* node) {
        heap.push_back(node);
        bubbleUp(heap.size() - 1);
    }

    Node* pop() {
        if (heap.empty()) return nullptr;
        Node* top = heap[0];
        heap[0] = heap.back();
        heap.pop_back();
        bubbleDown(0);
        return top;
    }

    int size() {
        return heap.size();
    }
};

// --- 2. CUSTOM DATA STRUCTURE: HASH MAP ---
// A generic-ish map for Char -> String (Codes)
struct HashNode {
    char key;
    string value;
    HashNode* next;
    HashNode(char k, string v) : key(k), value(v), next(nullptr) {}
};

class HashMap {
private:
    static const int TABLE_SIZE = 256;
    HashNode* table[TABLE_SIZE];

    int hashFunction(char key) {
        return (unsigned char)key % TABLE_SIZE;
    }

public:
    HashMap() {
        for (int i = 0; i < TABLE_SIZE; i++) table[i] = nullptr;
    }

    void put(char key, string value) {
        int idx = hashFunction(key);
        HashNode* entry = table[idx];
        
        // Update if exists
        while (entry != nullptr) {
            if (entry->key == key) {
                entry->value = value;
                return;
            }
            entry = entry->next;
        }
        
        // Insert new (Collision handling: Chaining)
        HashNode* newNode = new HashNode(key, value);
        newNode->next = table[idx];
        table[idx] = newNode;
    }

    string get(char key) {
        int idx = hashFunction(key);
        HashNode* entry = table[idx];
        while (entry != nullptr) {
            if (entry->key == key) return entry->value;
            entry = entry->next;
        }
        return "";
    }
    
    // Check if key exists (needed for frequency counting)
    bool exists(char key) {
        // For this specific logic, empty string return implies not found 
        // (simplified for this use case)
        return get(key) != ""; 
    }
};

// --- HUFFMAN LOGIC ---

// Recursive helper to generate codes
void generateCodes(Node* root, string str, HashMap& codes) {
    if (!root) return;
    if (!root->left && !root->right) {
        codes.put(root->ch, str);
    }
    generateCodes(root->left, str + "0", codes);
    generateCodes(root->right, str + "1", codes);
}

void compress(string inputFile, string outputFile) {
    // 1. Read File
    ifstream in(inputFile, ios::binary);
    string text((istreambuf_iterator<char>(in)), istreambuf_iterator<char>());
    in.close();

    // 2. Count Frequencies (Using Array as simplified Map for counting)
    int freqMap[256] = {0};
    for (char c : text) freqMap[(unsigned char)c]++;

    // 3. Build Heap
    MinHeap pq;
    for (int i = 0; i < 256; i++) {
        if (freqMap[i] > 0) {
            pq.push(new Node((char)i, freqMap[i]));
        }
    }

    // 4. Build Tree
    if (pq.size() == 0) return; // Empty file
    
    while (pq.size() > 1) {
        Node* left = pq.pop();
        Node* right = pq.pop();
        Node* sum = new Node('\0', left->freq + right->freq);
        sum->left = left;
        sum->right = right;
        pq.push(sum);
    }
    Node* root = pq.pop();

    // 5. Generate Codes (Using Custom HashMap)
    HashMap codes;
    generateCodes(root, "", codes);

    // 6. Encode
    string encodedStr = "";
    for (char c : text) {
        encodedStr += codes.get(c);
    }

    // 7. Padding
    int padding = 8 - (encodedStr.length() % 8);
    if (padding == 8) padding = 0;
    for (int i = 0; i < padding; i++) encodedStr += '0';

    // 8. Write File
    ofstream out(outputFile, ios::binary);
    
    // Header: [PaddingSize (1 byte)] [TableSize (1 byte)] [Char, Freq (5 bytes each)...]
    out.put((char)padding);
    
    // Count distinct chars for header size
    int distinctChars = 0;
    for(int i=0; i<256; i++) if(freqMap[i]>0) distinctChars++;
    out.put((char)distinctChars);

    for(int i=0; i<256; i++) {
        if(freqMap[i]>0) {
            out.put((char)i);
            out.write((char*)&freqMap[i], sizeof(int));
        }
    }
    
    // Body: Convert bits to bytes
    for (size_t i = 0; i < encodedStr.length(); i += 8) {
        string byteStr = encodedStr.substr(i, 8);
        char byte = (char)stoi(byteStr, nullptr, 2);
        out.put(byte);
    }
    out.close();
}

void decompress(string inputFile, string outputFile) {
    ifstream in(inputFile, ios::binary);
    
    char padding;
    in.get(padding);
    
    char tableSize;
    in.get(tableSize);
    int distinctChars = (unsigned char)tableSize;

    // Rebuild Frequency Map
    int freqMap[256] = {0};
    for(int i=0; i<distinctChars; i++) {
        char c;
        int f;
        in.get(c);
        in.read((char*)&f, sizeof(int));
        freqMap[(unsigned char)c] = f;
    }

    // Rebuild Tree (Same logic as compress)
    MinHeap pq;
    for (int i = 0; i < 256; i++) {
        if (freqMap[i] > 0) pq.push(new Node((char)i, freqMap[i]));
    }
    
    if (pq.size() == 0) return;

    while (pq.size() > 1) {
        Node* left = pq.pop();
        Node* right = pq.pop();
        Node* sum = new Node('\0', left->freq + right->freq);
        sum->left = left;
        sum->right = right;
        pq.push(sum);
    }
    Node* root = pq.pop();

    // Read bits and traverse tree
    ofstream out(outputFile, ios::binary);
    Node* curr = root;
    char byte;
    
    // Helper: read entire file remainder into string of bits (slow but simple)
    string bits = "";
    while(in.get(byte)) {
        for(int i=7; i>=0; i--) {
            bits += ((byte >> i) & 1) ? '1' : '0';
        }
    }
    
    // Remove padding
    if(bits.length() >= (int)padding)
        bits = bits.substr(0, bits.length() - (int)padding);

    // Decode
    for(char b : bits) {
        if(b == '0') curr = curr->left;
        else curr = curr->right;

        if(!curr->left && !curr->right) {
            out.put(curr->ch);
            curr = root;
        }
    }
    out.close();
    in.close();
}

int main(int argc, char* argv[]) {
    if (argc < 4) {
        cout << "Usage: ./huffman [compress|decompress] [input] [output]" << endl;
        return 1;
    }
    
    string action = argv[1];
    string input = argv[2];
    string output = argv[3];

    if (action == "compress") {
        compress(input, output);
    } else if (action == "decompress") {
        decompress(input, output);
    }

    return 0;
}