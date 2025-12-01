from flask import Flask, request, jsonify, render_template, send_from_directory, send_file
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import os

app = Flask(__name__, static_folder='../', template_folder='../')

KEY = b'Sixteen byte key'  # same key for both encryption & decryption

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/encrypt', methods=['POST'])
def encrypt_image():
    file = request.files.get('image')
    if not file:
        return jsonify({'error': 'No file uploaded'}), 400

    data = file.read()
    cipher = AES.new(KEY, AES.MODE_CBC)
    ct_bytes = cipher.encrypt(pad(data, AES.block_size))

    cipher_path = os.path.join('../', 'CipherImg.jpg')
    with open(cipher_path, 'wb') as f:
        f.write(cipher.iv + ct_bytes)  # save IV + cipher text

    return jsonify({'message': 'Encrypted!', 'cipher_file': 'CipherImg.jpg'})

@app.route('/decrypt', methods=['POST'])
def decrypt_image():
    try:
        cipher_path = os.path.join('../', 'CipherImg.jpg')
        with open(cipher_path, 'rb') as f:
            file_bytes = f.read()

        iv = file_bytes[:16]   # first 16 bytes are IV
        ct = file_bytes[16:]   # rest is ciphertext

        cipher = AES.new(KEY, AES.MODE_CBC, iv)
        pt = unpad(cipher.decrypt(ct), AES.block_size)

        output_path = os.path.join('../', 'DecryptedImg.jpg')
        with open(output_path, 'wb') as f:
            f.write(pt)

        return jsonify({'message': 'Decrypted!', 'decrypted_file': 'DecryptedImg.jpg'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/<path:path>')
def static_proxy(path):
    return send_from_directory('../', path)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
