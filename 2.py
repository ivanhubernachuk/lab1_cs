import os
import math
import base64
import bz2
from collections import Counter

BASE64_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

def manual_base64_encode(data_bytes):
    result = []
    
    for i in range(0, len(data_bytes), 3):
        chunk = data_bytes[i:i+3]
        
        if len(chunk) == 3:
            n = (chunk[0] << 16) + (chunk[1] << 8) + chunk[2]
            result.append(BASE64_ALPHABET[(n >> 18) & 63])
            result.append(BASE64_ALPHABET[(n >> 12) & 63])
            result.append(BASE64_ALPHABET[(n >> 6) & 63])
            result.append(BASE64_ALPHABET[n & 63])
        elif len(chunk) == 2:
            n = (chunk[0] << 16) + (chunk[1] << 8)
            result.append(BASE64_ALPHABET[(n >> 18) & 63])
            result.append(BASE64_ALPHABET[(n >> 12) & 63])
            result.append(BASE64_ALPHABET[(n >> 6) & 63])
            result.append('=')
        elif len(chunk) == 1:
            n = (chunk[0] << 16)
            result.append(BASE64_ALPHABET[(n >> 18) & 63])
            result.append(BASE64_ALPHABET[(n >> 12) & 63])
            result.append('=')
            result.append('=')
            
    return "".join(result)

def calculate_info(text_str):
    n = len(text_str)
    if n == 0:
        return 0, 0
    
    char_counts = Counter(text_str)
    h1 = 0.0
    for count in char_counts.values():
        p_i = count / n
        h1 -= p_i * math.log2(p_i)
        
    info_bytes = (h1 * n) / 8
    return h1, info_bytes

def main():
    folder = 'texts'
    files = ['text1.txt', 'text2.txt', 'text3.txt']
    
    print("=" * 85)
    print("2a. ПЕРЕВІРКА КОРЕКТНОСТІ ВЛАСНОГО АЛГОРИТМУ BASE64")
    print("=" * 85)
    print(f"{'Файл':<15} | {'Співпадіння зі стандартною бібліотекою (openssl)'}")
    print("-" * 85)
    
    file_data = {}
    
    for filename in files:
        filepath = os.path.join(folder, filename)
        if not os.path.exists(filepath):
            continue
            
        with open(filepath, 'rb') as f:
            raw_bytes = f.read()
            
        my_b64 = manual_base64_encode(raw_bytes)
        lib_b64 = base64.b64encode(raw_bytes).decode('utf-8')
        
        is_correct = (my_b64 == lib_b64)
        print(f"{filename:<15} | {'УСПІШНО (100% співпадіння)' if is_correct else 'ПОМИЛКА'}")
        
        out_filename = filename.replace('.txt', '_base64.txt')
        out_filepath = os.path.join(folder, out_filename)
        with open(out_filepath, 'w', encoding='utf-8') as out_f:
            out_f.write(my_b64)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            str_text = f.read()
            
        file_data[filename] = {
            'bytes': raw_bytes,
            'str_text': str_text,
            'b64_text': my_b64
        }

    print("\n" + "=" * 85)
    print("3. ДОСЛІДЖЕННЯ ТЕКСТІВ: ОРИГІНАЛ vs BASE64")
    print("=" * 85)
    print(f"{'Файл':<12} | {'Ориг. Розмір':<13} | {'B64 Розмір':<11} | {'Ориг. Інфо(байт)':<17} | {'B64 Інфо(байт)':<15}")
    print("-" * 85)
    
    for filename, data in file_data.items():
        orig_size = len(data['bytes'])
        b64_size = len(data['b64_text'])
        
        _, orig_info = calculate_info(data['str_text'])
        _, b64_info = calculate_info(data['b64_text'])
        
        data['orig_info'] = orig_info
        print(f"{filename:<12} | {orig_size:<13} | {b64_size:<11} | {orig_info:<17.2f} | {b64_info:<15.2f}")

    print("\n" + "=" * 85)
    print("4. ДОСЛІДЖЕННЯ СТИСНЕНИХ ФАЙЛІВ (bzip2) vs BASE64")
    print("=" * 85)
    print(f"{'Файл':<12} | {'bz2 Розмір':<11} | {'bz2+B64 Розмір':<15} | {'Ориг. Інфо':<11} | {'bz2+B64 Інфо':<15}")
    print("-" * 85)
    
    for filename, data in file_data.items():
        bz2_bytes = bz2.compress(data['bytes'])
        bz2_size = len(bz2_bytes)
        
        bz2_b64_text = manual_base64_encode(bz2_bytes)
        bz2_b64_size = len(bz2_b64_text)
        
        _, bz2_b64_info = calculate_info(bz2_b64_text)
        orig_info = data['orig_info']
        
        print(f"{filename:<12} | {bz2_size:<11} | {bz2_b64_size:<15} | {orig_info:<11.2f} | {bz2_b64_info:<15.2f}")
        
    print("=" * 85)

if __name__ == "__main__":
    main()