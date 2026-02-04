# import libraries
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from typing import Dict

# establish known variables
s1 = bytes.fromhex('a3f19c8d4e6b72f0')
s3 = bytes.fromhex('5e8b41c2d9f07a36')  

# the 5-byte keyhint derrived from clue.png
keyhint = bytes.fromhex('e2377ecff7')

# the given plaintext and ciphertext
P1_text = "This is a top secret message. Do not share it with anyone!"
P1 = P1_text.encode('utf-8')
# padding to AES block size which is 16 bytes
P1_padded = pad(P1, 16) 

C1_hex = ("3e40001d1bc6d179551288606d9404914c002383a158dbc45748957a845b3195eaf9ac3f1e34dc2ef8888c70399ec0acbed366b8e1fcc8b501f5763fe91862a3")
C1 = bytes.fromhex(C1_hex)

# taking only the first 16-byte because we only need the first 16 block for MITM
P1_block1 = P1_padded[:16]
C1_block1 = C1[:16]

# directory to print my output
output_dir = r"C:\Users\aruka\Downloads\2025project1_2025952848_TeresaDan"

# create the folder if it doesn't exist
os.makedirs(output_dir, exist_ok=True)

# path to the found keys file
recovered_keys_path = os.path.join(output_dir, "recovered_keys.txt")

# functions to help my code
# encrypt_ecb_block encrypts a single 16-byte block using AES-ECB with a 16-byte key and then returns the ciphertext
def encrypt_ecb_block(plaintext_block: bytes, key16: bytes) -> bytes:
    cipher = AES.new(key16, AES.MODE_ECB)
    return cipher.encrypt(plaintext_block)

# decrypt_ecb_block works similar to encrypt_ecb_block but decrypts a single 16-byte block using AES-ECB with a 16-byte key and returns the plaintext
def decrypt_ecb_block(cipher_block: bytes, key16: bytes) -> bytes:
    cipher = AES.new(key16, AES.MODE_ECB)
    return cipher.decrypt(cipher_block)

# establishing possible combinations to brute force = 16,777,216
all_combinations = 256 * 256 * 256 

# indices to help print progress at every 25% and boolean checks so it only print once per threshold
q1 = all_combinations // 4
q2 = all_combinations // 2
q3 = (3 * all_combinations) // 4
q4 = all_combinations - 1  # this is the last iteration index


# start off the mitm by building the table
print("START MITM:")
print("building table for encrypting p1")

# enc_table is a essentially a mapping in a dictionary, so that once I am able to get the middle value, I can look-up which k1 produce the value 
enc_table: Dict[bytes, bytes] = {}

for i in range(all_combinations):

    # create the three unknown bytes
    unknown_bytes = i.to_bytes(3, byteorder='big') 
    s2 = keyhint + unknown_bytes                    
    k1 = s1 + s2                                     

    # encrypt the first block with k1
    middle = encrypt_ecb_block(P1_block1, k1)

    # store mapping middle to s2 so I can recover s2 later if we find the same middle
    enc_table[middle] = s2

    # prints the progress at every 25%
    if i == q1:
        print(f"Progress: 25% ({i:,} / {all_combinations:,})")
    elif i == q2:
        print(f"Progress: 50% ({i:,} / {all_combinations:,})")
    elif i == q3:
        print(f"Progress: 75% ({i:,} / {all_combinations:,})")
    elif i == q4:
        print(f"Progress: 100% ({i+1:,} / {all_combinations:,})")

# printing to check that the table has been built
print(f"enc_table built with {all_combinations:,} entries.")


print("\nOTHER SIDE OF MITM:")
print("searching to decrypt C1:")
# setting variables to test
found = False
s2_found = None
s4_found = None

# iterating through all combinations to find the last 3 bytes
for i in range(all_combinations):
    unknown_bytes = i.to_bytes(3, byteorder='big')
    s4 = keyhint + unknown_bytes  
    k2 = s3 + s4                   

    # decrypt the ciphertext block with k2 
    middle = decrypt_ecb_block(C1_block1, k2)

    # checking if middle was produced by some k1 combination earlier
    if middle in enc_table:
        s2_found = enc_table[middle]
        s4_found = s4
        found = True
        print("MATCH FOUND!")
        print(f"s2 = {s2_found.hex()}")
        print(f"s4 = {s4_found.hex()}")
        break

    # printing progress
    if i == q1:
        print(f"Progress: 25% ({i:,} / {all_combinations:,})")
    elif i == q2:
        print(f"Progress: 50% ({i:,} / {all_combinations:,})")
    elif i == q3:
        print(f"Progress: 75% ({i:,} / {all_combinations:,})")
    elif i == q4:
        print(f"Progress: 100% ({i+1:,} / {all_combinations:,})")

print(f"{'match found!!' if found else 'no match found'}")

# if found something, verify the key and save it

if found and s2_found is not None and s4_found is not None:
    k1 = s1 + s2_found
    k2 = s3 + s4_found
    full_key = k1 + k2  

    # verify by encrypting the whole padded plaintext with k1 then k2
    cipher1 = AES.new(k1, AES.MODE_ECB)
    middle_full = cipher1.encrypt(P1_padded)

    cipher2 = AES.new(k2, AES.MODE_ECB)
    final_cipher = cipher2.encrypt(middle_full)

    # verifying if the final cipher matches with c1
    match_yes = (final_cipher == C1)

    # printing the results
    print(f"Verification result: {match_yes}")
    if match_yes:
        print("Keys have been verified. Saved keys to folder.")

        # writing the keys to a file and saving it to folder
        with open(recovered_keys_path, "w") as outf:
            outf.write("Recovered key parts and verification\n")
            outf.write(f"s1 = {s1.hex()}\n")
            outf.write(f"s2 = {s2_found.hex()}\n")
            outf.write(f"s3 = {s3.hex()}\n")
            outf.write(f"s4 = {s4_found.hex()}\n")
            outf.write(f"k1 = {k1.hex()}\n")
            outf.write(f"k2 = {k2.hex()}\n")
            outf.write(f"K_full = {full_key.hex()}\n")
            outf.write(f"Verified equals original ciphertext: {match_yes}\n")
else:
    # else print no match found
    print("No match was found.")

# printing out file location
print("\nfiles written to:")
print(f"{recovered_keys_path}")