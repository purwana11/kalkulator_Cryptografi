from flask import Flask, render_template, request, redirect, url_for, session, flash
from math import gcd
import re

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# ---------- Utilities ----------
def clean_letters(text):
    return ''.join(ch for ch in text.upper() if ch.isalpha())

def mod_inverse(a, m=26):
    a %= m
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None

def preserve_nonletters_transform(text, transform_func):
    result = []
    for ch in text:
        if ch.isalpha():
            base = 'A' if ch.isupper() else 'a'
            transformed_upper = transform_func(ch.upper())
            result.append(transformed_upper if ch.isupper() else transformed_upper.lower())
        else:
            result.append(ch)
    return ''.join(result)

def add_history(algorithm, mode, plaintext, key, result):
    history = session.get('history', [])
    history.insert(0, {
        'algorithm': algorithm,
        'mode': mode.title(),
        'input': plaintext[:120],
        'key': str(key),
        'result': result[:120]
    })
    session['history'] = history[:15]

# ---------- Caesar ----------
def caesar_cipher(text, shift, mode):
    shift = int(shift)
    if not 1 <= shift <= 25:
        raise ValueError('Shift Caesar harus berada pada rentang 1-25.')
    used_shift = shift if mode == 'encrypt' else -shift
    steps = [
        f"Rumus enkripsi: C = (P + k) mod 26",
        f"Rumus dekripsi: P = (C - k) mod 26",
        f"Key/shift k = {shift}. Mode {mode}: gunakan pergeseran {used_shift}."
    ]
    def transform(ch):
        x = ALPHABET.index(ch)
        y = (x + used_shift) % 26
        steps.append(f"{ch}: {x} -> ({x} {'+' if used_shift >= 0 else '-'} {abs(used_shift)}) mod 26 = {y} -> {ALPHABET[y]}")
        return ALPHABET[y]
    return preserve_nonletters_transform(text, transform), steps

# ---------- Vigenere ----------
def vigenere_cipher(text, keyword, mode):
    keyword = clean_letters(keyword)
    if not keyword:
        raise ValueError('Keyword Vigenere wajib berisi huruf.')
    key_nums = [ALPHABET.index(k) for k in keyword]
    steps = [
        "Rumus enkripsi: C_i = (P_i + K_i) mod 26",
        "Rumus dekripsi: P_i = (C_i - K_i) mod 26",
        f"Keyword = {keyword}; nilai key = {key_nums}. Keyword diulang mengikuti jumlah huruf input."
    ]
    idx = 0
    result = []
    for ch in text:
        if ch.isalpha():
            p = ALPHABET.index(ch.upper())
            k = key_nums[idx % len(key_nums)]
            y = (p + k) % 26 if mode == 'encrypt' else (p - k) % 26
            out = ALPHABET[y]
            result.append(out if ch.isupper() else out.lower())
            steps.append(f"{ch.upper()} dengan K={keyword[idx % len(keyword)]}({k}): {p} {'+' if mode == 'encrypt' else '-'} {k} mod 26 = {y} -> {out}")
            idx += 1
        else:
            result.append(ch)
    return ''.join(result), steps

# ---------- Affine ----------
def affine_cipher(text, a, b, mode):
    a, b = int(a), int(b)
    if gcd(a, 26) != 1:
        raise ValueError('Nilai a harus relatif prima dengan 26. Contoh valid: 1,3,5,7,9,11,15,17,19,21,23,25.')
    a_inv = mod_inverse(a, 26)
    steps = [
        "Rumus enkripsi: C = (aP + b) mod 26",
        "Rumus dekripsi: P = a^-1(C - b) mod 26",
        f"a = {a}, b = {b}, invers modular a^-1 = {a_inv}."
    ]
    def transform(ch):
        x = ALPHABET.index(ch)
        if mode == 'encrypt':
            y = (a * x + b) % 26
            steps.append(f"{ch}: ({a}*{x} + {b}) mod 26 = {y} -> {ALPHABET[y]}")
        else:
            y = (a_inv * (x - b)) % 26
            steps.append(f"{ch}: {a_inv}*({x} - {b}) mod 26 = {y} -> {ALPHABET[y]}")
        return ALPHABET[y]
    return preserve_nonletters_transform(text, transform), steps

# ---------- Matrix helpers for Hill ----------
def parse_matrix(raw, size):
    nums = [int(n) for n in re.findall(r'-?\d+', raw or '')]
    if len(nums) != size * size:
        raise ValueError(f'Matriks Hill {size}x{size} membutuhkan tepat {size*size} angka.')
    return [nums[i*size:(i+1)*size] for i in range(size)]

def det2(m):
    return m[0][0]*m[1][1] - m[0][1]*m[1][0]

def det3(m):
    return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
           -m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
           +m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))

def matrix_mod_inv(m, mod=26):
    n = len(m)
    if n == 2:
        d = det2(m) % mod
        inv_d = mod_inverse(d, mod)
        if inv_d is None:
            return None, d
        inv = [[m[1][1], -m[0][1]], [-m[1][0], m[0][0]]]
        return [[(inv_d * val) % mod for val in row] for row in inv], d
    if n == 3:
        d = det3(m) % mod
        inv_d = mod_inverse(d, mod)
        if inv_d is None:
            return None, d
        cof = []
        for r in range(3):
            cof_row = []
            for c in range(3):
                minor = [[m[i][j] for j in range(3) if j != c] for i in range(3) if i != r]
                cofactor = ((-1) ** (r+c)) * det2(minor)
                cof_row.append(cofactor)
            cof.append(cof_row)
        adj = [[cof[c][r] for c in range(3)] for r in range(3)]
        return [[(inv_d * val) % mod for val in row] for row in adj], d
    raise ValueError('Ukuran matriks tidak didukung.')

def mat_vec_mul(m, v):
    return [sum(m[i][j] * v[j] for j in range(len(v))) % 26 for i in range(len(v))]

def hill_cipher(text, matrix_raw, size, mode):
    size = int(size)
    matrix = parse_matrix(matrix_raw, size)
    used_matrix = matrix
    steps = [
        "Rumus Hill: C = K * P mod 26",
        "Rumus dekripsi: P = K^-1 * C mod 26",
        f"Matriks kunci K = {matrix}."
    ]
    inv_matrix, det = matrix_mod_inv(matrix)
    steps.append(f"det(K) mod 26 = {det}.")
    if inv_matrix is None:
        raise ValueError('Matriks tidak memiliki invers modulo 26, sehingga tidak valid untuk Hill Cipher.')
    if mode == 'decrypt':
        used_matrix = inv_matrix
        steps.append(f"Matriks invers K^-1 mod 26 = {inv_matrix}.")
    letters = clean_letters(text)
    pad_len = (-len(letters)) % size
    if pad_len:
        letters += 'X' * pad_len
        steps.append(f"Jumlah huruf tidak kelipatan {size}, ditambahkan padding {'X'*pad_len}.")
    result = []
    for i in range(0, len(letters), size):
        block = letters[i:i+size]
        vec = [ALPHABET.index(ch) for ch in block]
        out_vec = mat_vec_mul(used_matrix, vec)
        out_block = ''.join(ALPHABET[n] for n in out_vec)
        result.append(out_block)
        calc_lines = []
        for row in used_matrix:
            calc_lines.append(' + '.join(f'{row[j]}*{vec[j]}' for j in range(size)))
        steps.append(f"Blok {block} -> vektor {vec}; perkalian: [{'; '.join(calc_lines)}] mod 26 = {out_vec} -> {out_block}")
    return ''.join(result), steps, matrix, inv_matrix

# ---------- Playfair ----------
def playfair_matrix(keyword):
    keyword = clean_letters(keyword).replace('J', 'I')
    if not keyword:
        raise ValueError('Keyword Playfair wajib berisi huruf.')
    seen, seq = set(), []
    for ch in keyword + 'ABCDEFGHIKLMNOPQRSTUVWXYZ':
        if ch not in seen:
            seen.add(ch)
            seq.append(ch)
    return [seq[i*5:(i+1)*5] for i in range(5)]

def pos_in_matrix(matrix):
    return {matrix[r][c]: (r, c) for r in range(5) for c in range(5)}

def playfair_pairs(text, for_decrypt=False):
    letters = clean_letters(text).replace('J', 'I')
    if for_decrypt:
        if len(letters) % 2:
            letters += 'X'
        return [letters[i:i+2] for i in range(0, len(letters), 2)]
    pairs, i = [], 0
    while i < len(letters):
        a = letters[i]
        b = letters[i+1] if i+1 < len(letters) else 'X'
        if a == b:
            pairs.append(a + 'X')
            i += 1
        else:
            pairs.append(a + b)
            i += 2
    if pairs and len(pairs[-1]) == 1:
        pairs[-1] += 'X'
    return pairs

def playfair_cipher(text, keyword, mode):
    matrix = playfair_matrix(keyword)
    positions = pos_in_matrix(matrix)
    pairs = playfair_pairs(text, for_decrypt=(mode == 'decrypt'))
    steps = [
        "I/J digabung menjadi I dalam matriks 5x5.",
        "Aturan: baris sama geser kanan/kiri; kolom sama geser bawah/atas; selain itu ambil sudut persegi panjang.",
        f"Matriks Playfair = {matrix}.",
        f"Pairing huruf = {pairs}."
    ]
    result = []
    direction = 1 if mode == 'encrypt' else -1
    for pair in pairs:
        a, b = pair[0], pair[1]
        ra, ca = positions[a]
        rb, cb = positions[b]
        if ra == rb:
            oa = matrix[ra][(ca + direction) % 5]
            ob = matrix[rb][(cb + direction) % 5]
            rule = 'baris sama'
        elif ca == cb:
            oa = matrix[(ra + direction) % 5][ca]
            ob = matrix[(rb + direction) % 5][cb]
            rule = 'kolom sama'
        else:
            oa = matrix[ra][cb]
            ob = matrix[rb][ca]
            rule = 'persegi panjang'
        result.append(oa + ob)
        steps.append(f"{pair}: {a}=({ra+1},{ca+1}), {b}=({rb+1},{cb+1}) -> aturan {rule} -> {oa+ob}")
    return ''.join(result), steps, matrix, pairs

@app.route('/', methods=['GET', 'POST'])
def index():
    context = {'history': session.get('history', [])}
    if request.method == 'POST':
        algorithm = request.form.get('algorithm', 'caesar')
        mode = request.form.get('mode', 'encrypt')
        text = request.form.get('text', '')
        try:
            key_display = ''
            extra = {}
            if algorithm == 'caesar':
                key_display = request.form.get('caesar_shift', '3')
                result, steps = caesar_cipher(text, key_display, mode)
                title = 'Caesar Cipher'
            elif algorithm == 'vigenere':
                key_display = request.form.get('vigenere_key', '')
                result, steps = vigenere_cipher(text, key_display, mode)
                title = 'Vigenere Cipher'
            elif algorithm == 'affine':
                a = request.form.get('affine_a', '5')
                b = request.form.get('affine_b', '8')
                key_display = f'a={a}, b={b}'
                result, steps = affine_cipher(text, a, b, mode)
                title = 'Affine Cipher'
            elif algorithm == 'hill':
                size = request.form.get('hill_size', '2')
                raw = request.form.get('hill_matrix', '')
                key_display = f'{size}x{size}: {raw}'
                result, steps, matrix, inv_matrix = hill_cipher(text, raw, size, mode)
                title = 'Hill Cipher'
                extra = {'hill_matrix': matrix, 'hill_inverse': inv_matrix}
            elif algorithm == 'playfair':
                key_display = request.form.get('playfair_key', '')
                result, steps, matrix, pairs = playfair_cipher(text, key_display, mode)
                title = 'Playfair Cipher'
                extra = {'playfair_matrix': matrix, 'pairs': pairs}
            else:
                raise ValueError('Algoritma tidak dikenal.')
            add_history(title, mode, text, key_display, result)
            context.update({
                'result': result, 'steps': steps, 'selected_algorithm': algorithm,
                'selected_mode': mode, 'input_text': text, 'key_display': key_display,
                'title': title, **extra, 'history': session.get('history', [])
            })
        except Exception as exc:
            flash(str(exc), 'danger')
            context.update({'selected_algorithm': algorithm, 'selected_mode': mode, 'input_text': text})
    return render_template('index.html', **context)

@app.route('/clear-history')
def clear_history():
    session['history'] = []
    flash('History berhasil dihapus.', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
