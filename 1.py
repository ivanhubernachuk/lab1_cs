import os
import math
import gzip
import bz2
import lzma
import zipfile
import zlib
from collections import Counter

def calculate_all_metrics(text):
    n = len(text)
    if n == 0:
        return {}, 0, 0, 0, 0
    
    char_counts = Counter(text)
    probabilities = {char: count / n for char, count in char_counts.items()}
    
    h1 = 0.0
    for p_i in probabilities.values():
        h1 -= p_i * math.log2(p_i)
        
    info_single_bits = h1 * n
    info_single_bytes = info_single_bits / 8

    if n < 3:
        return probabilities, h1, info_single_bytes, h1, info_single_bytes

    bigrams = Counter(text[i:i+2] for i in range(n - 1))
    trigrams = Counter(text[i:i+3] for i in range(n - 2))
    
    h3_conditional = 0.0
    for trigram, tri_count in trigrams.items():
        p_xyz = tri_count / (n - 2)
        bigram = trigram[:2]
        bi_count = bigrams[bigram]
        p_x_given_yz = tri_count / bi_count
        h3_conditional -= p_xyz * math.log2(p_x_given_yz)

    info_trigram_bytes = (h3_conditional * n) / 8
    
    return probabilities, h1, info_single_bytes, h3_conditional, info_trigram_bytes

def compress_file(filepath):
    with open(filepath, 'rb') as f:
        data = f.read()
        
    base_name = os.path.basename(filepath)
    results = {}
    
    results['zlib'] = len(zlib.compress(data))
    
    with gzip.open(filepath + '.gz', 'wb') as f:
        f.write(data)
    results['gzip'] = os.path.getsize(filepath + '.gz')
    
    with bz2.open(filepath + '.bz2', 'wb') as f:
        f.write(data)
    results['bzip2'] = os.path.getsize(filepath + '.bz2')
    
    with lzma.open(filepath + '.xz', 'wb') as f:
        f.write(data)
    results['xz'] = os.path.getsize(filepath + '.xz')
    
    zip_path = filepath + '.zip'
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(filepath, arcname=base_name)
    results['zip'] = os.path.getsize(zip_path)
    
    return results

def format_char(c):
    if c == '\n': return '\\n'
    if c == '\t': return '\\t'
    if c == ' ': return 'пробіл'
    return c

def main():
    folder = 'texts'
    files = ['text1.txt', 'text2.txt', 'text3.txt']
    results_data = {}
    
    for filename in files:
        filepath = os.path.join(folder, filename)
        if not os.path.exists(filepath):
            print(f"Помилка: Файл {filepath} не знайдено!")
            continue
            
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
            
        orig_size = os.path.getsize(filepath)
        probs, h1, i1, h3, i3 = calculate_all_metrics(text)
        comp_results = compress_file(filepath)
        
        results_data[filename] = {
            'size': orig_size,
            'probs': probs,
            'h1': h1,
            'i1': i1,
            'h3': h3,
            'i3': i3,
            'comp': comp_results
        }

    print("=" * 76)
    print("a. Частоти (ймовірності) появи символів (Топ-5)")
    print("=" * 76)
    for file, data in results_data.items():
        sorted_probs = sorted(data['probs'].items(), key=lambda x: x[1], reverse=True)[:5]
        probs_str = ", ".join([f"'{format_char(k)}': {v:.4f}" for k, v in sorted_probs])
        print(f"{file}:\n   {probs_str}\n")

    print("=" * 76)
    print("b. Середня ентропія алфавіту")
    print("=" * 76)
    for file, data in results_data.items():
        print(f"{file}: {data['h1']:.4f} біт/символ")
    print()

    print("=" * 76)
    print("c. Кількість інформації та порівняння з розмірами файлів")
    print("=" * 76)
    for file, data in results_data.items():
        print(f"{file}:")
        print(f"   Фактичний розмір файлу: {data['size']} байт")
        print(f"   Кількість інфо (окремі символи): {data['i1']:.2f} байт")
        print(f"   Кількість інфо (з урахуванням триграм): {data['i3']:.2f} байт\n")

    print("=" * 76)
    print("d. Зведений вивід (Ентропія та Інформація)")
    print("=" * 76)
    print(f"{'Файл':<12} | {'Ентропія(H1)':<12} | {'Інфо(1-грам)':<15} | {'Інфо(3-грам)':<15}")
    print("-" * 71)
    for file, data in results_data.items():
        print(f"{file:<12} | {data['h1']:<12.4f} | {data['i1']:<15.2f} | {data['i3']:<15.2f}")
    print()

    print("=" * 78)
    print("e. Стиснення за допомогою 5 алгоритмів (за спаданням розміру)")
    print("=" * 78)
    print(f"{'Файл':<12} | {'Оригінал':<10} | {'zip':<8} | {'gzip':<8} | {'zlib':<8} | {'xz':<8} | {'bzip2':<8}")
    print("-" * 78)
    for file, data in results_data.items():
        c = data['comp']
        print(f"{file:<12} | {data['size']:<10} | {c['zip']:<8} | {c['gzip']:<8} | {c['zlib']:<8} | {c['xz']:<8} | {c['bzip2']:<8}")
    print("=" * 78)

if __name__ == "__main__":
    main()