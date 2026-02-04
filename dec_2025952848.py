# import libraries and helper function from enc.py
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from enc import split_256bit_key

# establish known keys as variables
k1 = "a3f19c8d4e6b72f0e2377ecff747b2cd"
k2 = "5e8b41c2d9f07a36e2377ecff78e725f"

# ciphertext to decrypt
C2_hex = "f0f1f84d807d9bfdf416a18ac5ab9c3b1a7a06e7b69e020d435ac230c6f1695e50dc5a139d217332f270363bdccffe1b"

# combined k1 and k2 for K
combined_keys = k1 + k2

# using the split key function in enc.py to split the 32 byte into two 16-byte values
try:
    k1_bytes, k2_bytes = split_256bit_key(combined_keys)
except Exception as e:
    raise SystemExit(f"ERROR! Could not split combined key: {e}")

C2 = bytes.fromhex(C2_hex)

# establishing output folder and creating file if it doesnt exist
output_dir = r"C:\Users\aruka\Downloads\2025project1_2025952848_TeresaDan"
os.makedirs(output_dir, exist_ok=True)
out_path = os.path.join(output_dir, "decrypted_p2.txt")

# the decryption function that decrypts the ciphertext - it first decrypts with k2 then k1 and then returns unpadded plaintext or as padded bytes
 
def decrypt_double_aes_ecb(ciphertext: bytes, k1: bytes, k2: bytes) -> bytes:

    # decrypting with k2 first
    cipher2 = AES.new(k2, AES.MODE_ECB)
    mid = cipher2.decrypt(ciphertext)

    # decrypting with k1 next
    cipher1 = AES.new(k1, AES.MODE_ECB)
    plaintext_padded = cipher1.decrypt(mid)

    # try to remove PKCS#7 padding
    try:
        plaintext = unpad(plaintext_padded, 16)
        return plaintext
    except ValueError:
        # if padding is invalid, it returns padded bytes so I can inspect raw output
        return plaintext_padded

# runs the decryption and saves the results
plaintext_bytes = decrypt_double_aes_ecb(C2, k1_bytes, k2_bytes)

# prints program is complete and where it is saved
print("Decryption complete.")
print(f"Saved output to: {out_path}")

# writes the results to file 
with open(out_path, "w", encoding="utf-8") as f:
    f.write("Decrypted Plaintext P2:\n")
    f.write(f"Hex: {plaintext_bytes.hex()}\n")
    f.write("\nText:\n")
    f.write(plaintext_bytes.decode("utf-8", errors="replace"))
