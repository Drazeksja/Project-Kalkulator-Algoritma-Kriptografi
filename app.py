import streamlit as st
import numpy as np
import string

# --- FUNGSI HELPER ---
def alphabet_index(c):
    return ord(c.upper()) - ord('A')

def index_to_char(i):
    return chr((i % 26) + ord('A'))

# --- VIGENERE CIPHER ---
def vigenere_cipher(text, key, mode='encrypt'):
    res = ""
    key = key.upper()
    text = text.upper().replace(" ", "")
    for i in range(len(text)):
        p = alphabet_index(text[i])
        k = alphabet_index(key[i % len(key)])
        if mode == 'encrypt':
            res += index_to_char(p + k)
        else:
            res += index_to_char(p - k)
    return res

# --- AFFINE CIPHER ---
def affine_cipher(text, a, b, mode='encrypt'):
    res = ""
    text = text.upper().replace(" ", "")
    # Cari invers modular a mod 26 untuk dekripsi
    a_inv = 0
    for i in range(26):
        if (a * i) % 26 == 1:
            a_inv = i
            break
    
    for char in text:
        p = alphabet_index(char)
        if mode == 'encrypt':
            res += index_to_char(a * p + b)
        else:
            res += index_to_char(a_inv * (p - b))
    return res

# --- PLAYFAIR CIPHER ---
def prepare_playfair_key(key):
    key = key.upper().replace("J", "I").replace(" ", "")
    matrix = []
    for char in key + string.ascii_uppercase:
        if char not in matrix and char != 'J':
            matrix.append(char)
    return [matrix[i:i+5] for i in range(0, 25, 5)]

def playfair_cipher(text, key_str, mode='encrypt'):
    matrix = prepare_playfair_key(key_str)
    # Map positions
    pos = {matrix[r][c]: (r, c) for r in range(5) for c in range(5)}
    
    text = text.upper().replace("J", "I").replace(" ", "")
    # Digraph preparation
    i = 0
    prepared_text = ""
    while i < len(text):
        a = text[i]
        b = text[i+1] if i+1 < len(text) else 'X'
        if a == b:
            prepared_text += a + 'X'
            i += 1
        else:
            prepared_text += a + b
            i += 2
    
    res = ""
    shift = 1 if mode == 'encrypt' else -1
    for i in range(0, len(prepared_text), 2):
        r1, c1 = pos[prepared_text[i]]
        r2, c2 = pos[prepared_text[i+1]]
        
        if r1 == r2: # Same row
            res += matrix[r1][(c1 + shift) % 5] + matrix[r2][(c2 + shift) % 5]
        elif c1 == c2: # Same column
            res += matrix[(r1 + shift) % 5][c1] + matrix[(r2 + shift) % 5][c2]
        else: # Rectangle
            res += matrix[r1][c2] + matrix[r2][c1]
    return res

# --- HILL CIPHER (2x2) ---
def hill_cipher(text, key_matrix, mode='encrypt'):
    text = text.upper().replace(" ", "")
    if len(text) % 2 != 0: text += "X"
    
    res = ""
    matrix = np.array(key_matrix)
    
    if mode == 'decrypt':
        det = int(np.round(np.linalg.det(matrix))) % 26
        det_inv = -1
        for i in range(26):
            if (det * i) % 26 == 1:
                det_inv = i
                break
        if det_inv == -1: return "Matriks tidak memiliki invers!"
        # Adjugate matrix for 2x2
        matrix = (det_inv * np.array([[matrix[1,1], -matrix[0,1]], [-matrix[1,0], matrix[0,0]]])) % 26

    for i in range(0, len(text), 2):
        vec = np.array([alphabet_index(text[i]), alphabet_index(text[i+1])])
        cipher_vec = np.dot(matrix, vec) % 26
        res += index_to_char(int(cipher_vec[0])) + index_to_char(int(cipher_vec[1]))
    return res

# --- ENIGMA CIPHER  ---
def enigma_simple(text, rotor_pos):
    # Rotor sederhana dan Reflektor B
    rotor = "EKMFLGDQVZNTOWYHXUSPAIBRCJ"
    reflector = "YRUHQSLDPXNGOKMIEBFZCWVJAT"
    res = ""
    offset = rotor_pos
    for char in text.upper():
        if char not in string.ascii_uppercase: continue
        # Forward through rotor
        p = (alphabet_index(char) + offset) % 26
        p = alphabet_index(rotor[p])
        # Reflector
        p = alphabet_index(reflector[p])
        # Backward through rotor
        p = rotor.find(index_to_char(p))
        p = (p - offset) % 26
        res += index_to_char(p)
        offset = (offset + 1) % 26 # Step rotor
    return res

st.set_page_config(page_title="Kalkulator Kripto", layout="centered")
st.title("Kalkulator Enkripsi-Dekripsi")
st.write("Implementasi algoritma kriptografi klasik berbasis web.")

cipher_type = st.sidebar.selectbox("Pilih Algoritma", 
    ["Vigenere", "Affine", "Playfair", "Hill (2x2)", "Enigma (Simple)"])

mode = st.radio("Mode", ["Enkripsi", "Dekripsi"])
input_text = st.text_area("Masukkan Teks")

result = ""

if cipher_type == "Vigenere":
    key = st.text_input("Kata Kunci (Huruf)")
    if st.button("Proses"):
        result = vigenere_cipher(input_text, key, 'encrypt' if mode == "Enkripsi" else 'decrypt')

elif cipher_type == "Affine":
    col1, col2 = st.columns(2)
    a = col1.number_input("Key a (Harus ganjil & bukan 13)", value=3)
    b = col2.number_input("Key b", value=5)
    if st.button("Proses"):
        result = affine_cipher(input_text, a, b, 'encrypt' if mode == "Enkripsi" else 'decrypt')

elif cipher_type == "Playfair":
    key = st.text_input("Kata Kunci")
    if st.button("Proses"):
        result = playfair_cipher(input_text, key, 'encrypt' if mode == "Enkripsi" else 'decrypt')

elif cipher_type == "Hill (2x2)":
    st.write("Masukkan Matriks 2x2")
    c1, c2 = st.columns(2)
    k11 = c1.number_input("k11", value=3)
    k12 = c2.number_input("k12", value=3)
    k21 = c1.number_input("k21", value=2)
    k22 = c2.number_input("k22", value=5)
    if st.button("Proses"):
        result = hill_cipher(input_text, [[k11, k12], [k21, k22]], 'encrypt' if mode == "Enkripsi" else 'decrypt')

elif cipher_type == "Enigma (Simple)":
    pos = st.slider("Posisi Awal Rotor", 0, 25, 0)
    if st.button("Proses"):
        # Enigma adalah simetris (enkripsi = dekripsi)
        result = enigma_simple(input_text, pos)

if result:
    st.success(f"Hasil: {result}")