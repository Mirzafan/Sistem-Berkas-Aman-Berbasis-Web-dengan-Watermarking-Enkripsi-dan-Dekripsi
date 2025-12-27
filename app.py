from flask import Flask, render_template, request, send_file, jsonify
from watermark import apply_watermark, apply_watermark_to_image, apply_watermark_to_pdf_page
from crypto import encrypt_file, decrypt_file
from PIL import Image
import os, uuid, io, base64, tempfile

# Import PDF libraries
try:
    from pdf2image import convert_from_path
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Import POPPLER_PATH from watermark module
try:
    from watermark import POPPLER_PATH
except:
    POPPLER_PATH = None

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        action = request.form.get("action", "watermark")
        
        if action == "watermark":
            file = request.files["file"]
            watermark = request.files.get("watermark")

            transparency = int(request.form["opacity"])
            scale = int(request.form["scale"])
            position = request.form["position"]
            
            # 🔹 Ambil metode algoritma watermarking
            method = request.form.get("method", "dwt_svd_lsb")
            alpha = float(request.form.get("alpha", "0.1"))

            # 🔹 Ambil nama & ekstensi file asli
            original_name = file.filename
            name, ext = os.path.splitext(original_name)

            # 🔹 Simpan file upload
            temp_name = f"{name}_{uuid.uuid4().hex}{ext}"
            filepath = os.path.join(UPLOAD_FOLDER, temp_name)
            file.save(filepath)

            # 🔹 Proses watermark dengan algoritma kriptografi modern
            result = apply_watermark(filepath, watermark, transparency, scale, position, method=method, alpha=alpha)

            # 🔹 Enkripsi → Dekripsi (internal server)
            encrypted = encrypt_file(result)
            decrypted = decrypt_file(encrypted)

            # 🔹 Nama file final untuk user
            final_filename = f"{name}_watermarked{ext}"

            return send_file(
                decrypted,
                as_attachment=True,
                download_name=final_filename
            )
        
        elif action == "encrypt":
            file = request.files["file"]
            password = request.form.get("password", "")
            salt = request.form.get("salt", "watermark-salt")

            if not password:
                return jsonify({"error": "Password diperlukan untuk enkripsi"}), 400

            # 🔹 Ambil nama & ekstensi file asli
            original_name = file.filename
            name, ext = os.path.splitext(original_name)

            # 🔹 Simpan file upload
            temp_name = f"{name}_{uuid.uuid4().hex}{ext}"
            filepath = os.path.join(UPLOAD_FOLDER, temp_name)
            file.save(filepath)

            try:
                # 🔹 Enkripsi file
                encrypted_path = encrypt_file(filepath, password=password, salt=salt)

                # 🔹 Nama file final untuk user
                final_filename = f"{name}_encrypted.enc"

                return send_file(
                    encrypted_path,
                    as_attachment=True,
                    download_name=final_filename
                )
            except Exception as e:
                return jsonify({"error": f"Gagal enkripsi: {str(e)}"}), 400
        
        elif action == "decrypt":
            file = request.files["file"]
            password = request.form.get("password", "")
            salt = request.form.get("salt", "watermark-salt")

            if not password:
                return jsonify({"error": "Password diperlukan untuk dekripsi"}), 400

            # 🔹 Ambil nama & ekstensi file asli
            original_name = file.filename
            name, ext = os.path.splitext(original_name)

            # 🔹 Simpan file upload
            temp_name = f"{name}_{uuid.uuid4().hex}{ext}"
            filepath = os.path.join(UPLOAD_FOLDER, temp_name)
            file.save(filepath)

            try:
                # 🔹 Validasi file harus .enc
                if not original_name.lower().endswith('.enc'):
                    return jsonify({"error": "File harus berformat .enc untuk dekripsi"}), 400
                
                # 🔹 Dekripsi file
                decrypted_path = decrypt_file(filepath, password=password, salt=salt)

                # 🔹 Ambil nama file dari path hasil dekripsi
                decrypted_filename = os.path.basename(decrypted_path)
                decrypted_name, decrypted_ext = os.path.splitext(decrypted_filename)
                
                # Bersihkan nama file (hapus suffix _decrypted jika ada)
                if decrypted_name.endswith("_decrypted"):
                    clean_name = decrypted_name.replace("_decrypted", "")
                elif decrypted_name.endswith("_encrypted"):
                    clean_name = decrypted_name.replace("_encrypted", "")
                else:
                    clean_name = decrypted_name
                
                # Gunakan ekstensi dari file hasil dekripsi
                final_filename = clean_name + decrypted_ext if decrypted_ext else clean_name
                
                return send_file(
                    decrypted_path,
                    as_attachment=True,
                    download_name=final_filename
                )
            except ValueError as e:
                return jsonify({"error": str(e)}), 400
            except Exception as e:
                return jsonify({"error": f"Gagal dekripsi: {str(e)}"}), 400

    return render_template("index.html")


@app.route("/preview", methods=["POST"])
def preview():
    """Endpoint untuk generate preview watermarking yang akurat dengan algoritma kriptografi"""
    try:
        file = request.files.get("file")
        watermark = request.files.get("watermark")
        
        if not file:
            return jsonify({"error": "File diperlukan"}), 400
        
        # Ambil parameter
        opacity = int(request.form.get("opacity", 60))
        scale = int(request.form.get("scale", 100))
        position = request.form.get("position", "center")
        method = request.form.get("method", "dwt_svd_lsb")
        alpha = float(request.form.get("alpha", "0.1"))
        
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        # Handle PDF files
        if file_ext == ".pdf":
            if not PDF_AVAILABLE:
                return jsonify({"error": "PDF preview memerlukan pdf2image dan Poppler"}), 400
            
            # Simpan file PDF sementara
            temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
            file.seek(0)
            temp_pdf.write(file.read())
            temp_pdf.close()
            
            try:
                # Convert hanya halaman pertama untuk preview
                if POPPLER_PATH:
                    pages = convert_from_path(temp_pdf.name, dpi=150, poppler_path=POPPLER_PATH, first_page=1, last_page=1)
                else:
                    pages = convert_from_path(temp_pdf.name, dpi=150, first_page=1, last_page=1)
                
                if not pages:
                    return jsonify({"error": "Gagal membaca PDF"}), 400
                
                # Apply watermark ke halaman pertama dengan algoritma kriptografi
                first_page = pages[0].convert("RGBA")
                watermarked_page = apply_watermark_to_pdf_page(
                    first_page, watermark, opacity, scale, position, method=method, alpha=alpha, add_visual_overlay=False
                )
                
                # Convert ke RGB
                watermarked_page = watermarked_page.convert("RGB")
                
                # Convert ke base64 untuk preview
                buffer = io.BytesIO()
                watermarked_page.save(buffer, format="JPEG", quality=90)
                buffer.seek(0)
                image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
                
                # Cleanup
                os.unlink(temp_pdf.name)
                
                return jsonify({
                    "success": True,
                    "image": f"data:image/jpeg;base64,{image_base64}",
                    "type": "pdf"
                })
                
            except Exception as e:
                # Cleanup on error
                try:
                    os.unlink(temp_pdf.name)
                except:
                    pass
                return jsonify({"error": f"Gagal generate preview PDF: {str(e)}"}), 400
        
        # Handle image files (JPG, PNG)
        elif file_ext in [".jpg", ".jpeg", ".png"]:
            # Buka image
            file.seek(0)
            image = Image.open(file).convert("RGBA")
            
            # Apply watermark dengan algoritma kriptografi (tanpa visual overlay untuk preview akurat)
            watermarked_image = apply_watermark_to_image(
                image, watermark, opacity, scale, position, method=method, alpha=alpha, add_visual_overlay=False
            )
            
            # Convert ke RGB jika perlu
            if file_ext in [".jpg", ".jpeg"]:
                watermarked_image = watermarked_image.convert("RGB")
            
            # Convert ke base64 untuk preview
            buffer = io.BytesIO()
            if file_ext in [".jpg", ".jpeg"]:
                watermarked_image.save(buffer, format="JPEG", quality=95)
            else:
                watermarked_image.save(buffer, format="PNG")
            
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            mime_type = "image/jpeg" if file_ext in [".jpg", ".jpeg"] else "image/png"
            
            return jsonify({
                "success": True,
                "image": f"data:{mime_type};base64,{image_base64}",
                "type": "image"
            })
        else:
            return jsonify({"error": "Format file tidak didukung untuk preview"}), 400
        
    except Exception as e:
        return jsonify({"error": f"Gagal generate preview: {str(e)}"}), 400


if __name__ == "__main__":
    app.run(debug=True)
