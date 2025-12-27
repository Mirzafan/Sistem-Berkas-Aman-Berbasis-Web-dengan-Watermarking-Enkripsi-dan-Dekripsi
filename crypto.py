from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
import os

PASSWORD = b"secure-password"
SALT = b"watermark-salt"

def get_key(password=None, salt=None):
    """Generate encryption key using PBKDF2-HMAC with SHA-256"""
    if password is None:
        password = PASSWORD
    if salt is None:
        salt = SALT
    
    if isinstance(password, str):
        password = password.encode('utf-8')
    if isinstance(salt, str):
        salt = salt.encode('utf-8')
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000
    )
    return kdf.derive(password)

def encrypt_file(path, password=None, salt=None):
    """Encrypt file using AES-GCM with PBKDF2-HMAC-SHA256 key derivation"""
    data = open(path, "rb").read()
    key = get_key(password, salt)
    aes = AESGCM(key)
    nonce = os.urandom(12)
    encrypted = aes.encrypt(nonce, data, None)

    # Simpan ekstensi asli di awal file (setelah nonce)
    # Format: [nonce 12 bytes][ext_length 1 byte][ext_bytes][encrypted_data]
    original_ext = os.path.splitext(path)[1]
    ext_bytes = original_ext.encode('utf-8')
    ext_length = len(ext_bytes)
    
    if ext_length > 255:
        ext_length = 0  # Jika terlalu panjang, abaikan
    
    out = path + ".enc"
    with open(out, "wb") as f:
        f.write(nonce)
        f.write(bytes([ext_length]))  # 1 byte untuk panjang ekstensi
        if ext_length > 0:
            f.write(ext_bytes)
        f.write(encrypted)
    return out

def decrypt_file(path, password=None, salt=None):
    """Decrypt file using AES-GCM with PBKDF2-HMAC-SHA256 key derivation"""
    raw = open(path, "rb").read()
    
    # Validasi ukuran file minimal (nonce 12 bytes + minimal data)
    if len(raw) < 13:
        raise ValueError("File terlalu kecil atau bukan file terenkripsi yang valid")
    
    key = get_key(password, salt)
    aes = AESGCM(key)

    nonce = raw[:12]
    original_ext = ""
    decrypted = None
    
    # Coba format baru dulu: [nonce 12 bytes][ext_length 1 byte][ext_bytes][encrypted_data]
    if len(raw) >= 14:
        ext_length = raw[12]
        # Jika ext_length masuk akal (0-50, karena ekstensi biasanya pendek)
        if 0 <= ext_length <= 50 and len(raw) >= 13 + ext_length:
            try:
                offset = 13
                if ext_length > 0:
                    ext_bytes = raw[13:13+ext_length]
                    original_ext = ext_bytes.decode('utf-8', errors='ignore')
                    offset = 13 + ext_length
                
                encrypted_data = raw[offset:]
                
                if len(encrypted_data) > 0:
                    # Coba dekripsi dengan format baru
                    decrypted = aes.decrypt(nonce, encrypted_data, None)
            except:
                # Jika gagal, reset dan coba format lama
                original_ext = ""
                decrypted = None
    
    # Jika format baru gagal atau tidak terdeteksi, gunakan format lama
    if decrypted is None:
        # Format lama: [nonce 12 bytes][encrypted_data]
        encrypted_data = raw[12:]
        if len(encrypted_data) == 0:
            raise ValueError("File terenkripsi tidak memiliki data")
        
        try:
            decrypted = aes.decrypt(nonce, encrypted_data, None)
        except Exception as e:
            raise ValueError(f"Gagal dekripsi: Password atau salt salah, atau file rusak. {str(e)}")

    # Tentukan output path dengan ekstensi asli jika ada
    if path.endswith(".enc"):
        base_path = path[:-4]  # Hapus .enc dari akhir
    else:
        base_path = path
    
    # Gunakan ekstensi asli jika tersedia
    if original_ext:
        # Hapus ekstensi yang mungkin sudah ada dan ganti dengan yang asli
        base_without_ext = os.path.splitext(base_path)[0]
        out = base_without_ext + original_ext
    else:
        # Jika tidak ada ekstensi yang disimpan, gunakan nama file tanpa ekstensi
        base_without_ext = os.path.splitext(base_path)[0]
        out = base_without_ext + "_decrypted"
    
    with open(out, "wb") as f:
        f.write(decrypted)
    return out
