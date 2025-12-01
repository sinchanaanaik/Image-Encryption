from flask import Flask, render_template, request
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from PIL import Image
import random

# ---------------- Paths ----------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'input_images')
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output_images')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static')
)

# ---------------- AES Settings ----------------
AES_KEY = b'1234567890123456'  # 16 bytes key
AES_IV = b'1234567890123456'   # 16 bytes IV for CBC mode

# ---------------- Helper Functions ----------------
def aes_encrypt_image(input_path, cipher_path):
    with open(input_path, 'rb') as f:
        data = f.read()
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    encrypted = cipher.encrypt(pad(data, AES.block_size))
    with open(cipher_path, 'wb') as f:
        f.write(encrypted)

def aes_decrypt_image(cipher_path, output_path):
    with open(cipher_path, 'rb') as f:
        data = f.read()
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    decrypted = unpad(cipher.decrypt(data), AES.block_size)
    with open(output_path, 'wb') as f:
        f.write(decrypted)

def vc_generate_shares(img_path, share1_path, share2_path):
    """Generate two VC shares from the original image."""
    img = Image.open(img_path).convert('RGB')
    share1 = Image.new('RGB', img.size)
    share2 = Image.new('RGB', img.size)
    for x in range(img.width):
        for y in range(img.height):
            r, g, b = img.getpixel((x, y))
            r1, g1, b1 = random.randint(0, r), random.randint(0, g), random.randint(0, b)
            r2, g2, b2 = r - r1, g - g1, b - b1
            share1.putpixel((x, y), (r1, g1, b1))
            share2.putpixel((x, y), (r2, g2, b2))
    share1.save(share1_path)
    share2.save(share2_path)

def vc_merge_shares(share1_path, share2_path, merged_path):
    """Merge two VC shares to reconstruct the original image."""
    s1 = Image.open(share1_path).convert('RGB')
    s2 = Image.open(share2_path).convert('RGB')
    merged = Image.new('RGB', s1.size)
    for x in range(s1.width):
        for y in range(s1.height):
            r1, g1, b1 = s1.getpixel((x, y))
            r2, g2, b2 = s2.getpixel((x, y))
            merged.putpixel((x, y), (
                min(r1 + r2, 255),
                min(g1 + g2, 255),
                min(b1 + b2, 255)
            ))
    merged.save(merged_path)

# ---------------- Routes ----------------
@app.route('/')
def index():
    return render_template('index.html', share1=None, share2=None, decrypted=None)

@app.route('/encrypt', methods=['POST'])
def encrypt():
    if 'image' not in request.files:
        return "No file part"
    file = request.files['image']
    if file.filename == '':
        return "No selected file"

    # Save original image
    original_path = os.path.join(UPLOAD_FOLDER, 'OriginalImg.jpg')
    file.save(original_path)

    # Generate VC shares
    share1_path = os.path.join(UPLOAD_FOLDER, 'Share1.png')
    share2_path = os.path.join(UPLOAD_FOLDER, 'Share2.png')
    vc_generate_shares(original_path, share1_path, share2_path)

    # AES encrypt the original image (optional)
    cipher_path = os.path.join(UPLOAD_FOLDER, 'CipherImg.bin')
    aes_encrypt_image(original_path, cipher_path)

    return render_template('index.html', share1='Share1.png', share2='Share2.png', decrypted=None)

@app.route('/decrypt', methods=['POST'])
def decrypt():
    share1_path = os.path.join(UPLOAD_FOLDER, 'Share1.png')
    share2_path = os.path.join(UPLOAD_FOLDER, 'Share2.png')
    decrypted_path = os.path.join(OUTPUT_FOLDER, 'DecryptedImg.jpg')

    # Merge VC shares to reconstruct original image
    vc_merge_shares(share1_path, share2_path, decrypted_path)

    # AES decryption (optional, using encrypted file)
    # aes_decrypt_image(os.path.join(UPLOAD_FOLDER, 'CipherImg.bin'), os.path.join(OUTPUT_FOLDER, 'AESDecryptedImg.jpg'))

    return render_template('index.html', share1='Share1.png', share2='Share2.png', decrypted='DecryptedImg.jpg')

if __name__ == '__main__':
    app.run(debug=True)
