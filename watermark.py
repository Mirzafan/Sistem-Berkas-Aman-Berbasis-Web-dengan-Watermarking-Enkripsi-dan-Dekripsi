import os
import numpy as np
from PIL import Image
import io

# Try to import required libraries for advanced watermarking
try:
    import pywt
    DWT_AVAILABLE = True
except ImportError:
    DWT_AVAILABLE = False

try:
    from scipy.fftpack import dct, idct
    DCT_AVAILABLE = True
except ImportError:
    try:
        from scipy.fft import dct, idct
        DCT_AVAILABLE = True
    except ImportError:
        DCT_AVAILABLE = False

# Try to import PDF libraries
try:
    from pdf2image import convert_from_path
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Try to find Poppler path
POPPLER_PATH = None

if PDF_AVAILABLE:
    POPPLER_PATH = os.environ.get('POPPLER_PATH')
    
    if not POPPLER_PATH:
        common_paths = [
            r"C:\poppler\Library\bin",
            r"C:\poppler\bin",
            r"C:\Program Files\poppler\bin",
            r"C:\Program Files (x86)\poppler\bin",
            os.path.join(os.path.expanduser("~"), "poppler", "bin"),
            os.path.join(os.path.expanduser("~"), "poppler", "Library", "bin"),
        ]
        for path in common_paths:
            if os.path.exists(path) and os.path.exists(os.path.join(path, "pdftoppm.exe")):
                POPPLER_PATH = path
                break
    
    if not POPPLER_PATH:
        project_paths = [
            os.path.join(os.path.dirname(__file__), "poppler", "Library", "bin"),
            os.path.join(os.path.dirname(__file__), "poppler", "bin"),
        ]
        for path in project_paths:
            if os.path.exists(path) and os.path.exists(os.path.join(path, "pdftoppm.exe")):
                POPPLER_PATH = path
                break

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter, A4
    from PyPDF2 import PdfReader, PdfWriter
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


# ==================== ALGORITMA KRIPTOGRAFI WATERMARKING ====================

def embed_watermark_dwt_svd(image_array, watermark_array, alpha=0.1):
    """
    Embed watermark menggunakan DWT (Discrete Wavelet Transform) + SVD (Singular Value Decomposition)
    Metode robust untuk watermarking di frequency domain
    """
    if not DWT_AVAILABLE:
        raise ImportError("PyWavelets diperlukan untuk DWT. Install dengan: pip install PyWavelets")
    
    # Konversi ke grayscale jika perlu
    if len(image_array.shape) == 3:
        image_gray = np.mean(image_array, axis=2).astype(np.uint8)
    else:
        image_gray = image_array.astype(np.uint8)
    
    # Resize watermark jika perlu
    if watermark_array.shape[0] > image_gray.shape[0] or watermark_array.shape[1] > image_gray.shape[1]:
        watermark_resized = np.array(Image.fromarray(watermark_array).resize(
            (image_gray.shape[1] // 4, image_gray.shape[0] // 4)
        ))
    else:
        watermark_resized = watermark_array
    
    # Konversi watermark ke binary
    if len(watermark_resized.shape) == 3:
        watermark_binary = np.mean(watermark_resized, axis=2) > 128
    else:
        watermark_binary = watermark_resized > 128
    
    watermark_binary = watermark_binary.astype(np.float64)
    
    # DWT pada host image
    coeffs = pywt.dwt2(image_gray.astype(np.float64), 'haar')
    LL, (LH, HL, HH) = coeffs
    
    # SVD pada LL subband
    U, S, Vt = np.linalg.svd(LL, full_matrices=False)
    
    # Embed watermark ke singular values
    watermark_flat = watermark_binary.flatten()
    max_embed = min(len(S), len(watermark_flat))
    
    # Embed dengan alpha (strength factor)
    S_watermarked = S.copy()
    for i in range(max_embed):
        S_watermarked[i] = S[i] + alpha * watermark_flat[i] * S[i]
    
    # Reconstruct LL dengan SVD
    LL_watermarked = U @ np.diag(S_watermarked) @ Vt
    
    # Inverse DWT
    coeffs_watermarked = (LL_watermarked, (LH, HL, HH))
    image_watermarked = pywt.idwt2(coeffs_watermarked, 'haar')
    
    # Normalize dan convert kembali
    image_watermarked = np.clip(image_watermarked, 0, 255).astype(np.uint8)
    
    # Jika original image adalah RGB, gabungkan kembali
    if len(image_array.shape) == 3:
        result = np.zeros_like(image_array)
        for i in range(3):
            result[:, :, i] = image_watermarked
        return result
    else:
        return image_watermarked


def embed_watermark_lsb(image_array, watermark_array):
    """
    Embed watermark menggunakan LSB (Least Significant Bit)
    Metode spatial domain yang tidak terlihat
    """
    # Konversi ke grayscale jika perlu
    if len(image_array.shape) == 3:
        image_gray = np.mean(image_array, axis=2).astype(np.uint8)
    else:
        image_gray = image_array.astype(np.uint8)
    
    # Resize watermark
    if watermark_array.shape[0] > image_gray.shape[0] or watermark_array.shape[1] > image_gray.shape[1]:
        watermark_resized = np.array(Image.fromarray(watermark_array).resize(
            (image_gray.shape[1], image_gray.shape[0])
        ))
    else:
        watermark_resized = watermark_array
    
    # Konversi watermark ke binary
    if len(watermark_resized.shape) == 3:
        watermark_binary = np.mean(watermark_resized, axis=2) > 128
    else:
        watermark_binary = watermark_resized > 128
    
    # Embed menggunakan LSB
    image_watermarked = image_gray.copy()
    watermark_flat = watermark_binary.flatten()
    
    h, w = image_watermarked.shape
    max_pixels = h * w
    
    for i in range(min(len(watermark_flat), max_pixels)):
        row = i // w
        col = i % w
        # Set LSB dari pixel sesuai dengan watermark bit
        image_watermarked[row, col] = (image_watermarked[row, col] & 0xFE) | (1 if watermark_flat[i] else 0)
    
    # Jika original image adalah RGB, gabungkan kembali
    if len(image_array.shape) == 3:
        result = np.zeros_like(image_array)
        for i in range(3):
            result[:, :, i] = image_watermarked
        return result
    else:
        return image_watermarked


def embed_watermark_dct(image_array, watermark_array, alpha=0.1):
    """
    Embed watermark menggunakan DCT (Discrete Cosine Transform)
    Metode frequency domain alternatif
    """
    if not DCT_AVAILABLE:
        raise ImportError("scipy atau numpy diperlukan untuk DCT")
    
    # Konversi ke grayscale jika perlu
    if len(image_array.shape) == 3:
        image_gray = np.mean(image_array, axis=2).astype(np.uint8)
    else:
        image_gray = image_array.astype(np.uint8)
    
    # Resize watermark
    if watermark_array.shape[0] > image_gray.shape[0] or watermark_array.shape[1] > image_gray.shape[1]:
        watermark_resized = np.array(Image.fromarray(watermark_array).resize(
            (image_gray.shape[1] // 8, image_gray.shape[0] // 8)
        ))
    else:
        watermark_resized = watermark_array
    
    # Konversi watermark ke binary
    if len(watermark_resized.shape) == 3:
        watermark_binary = np.mean(watermark_resized, axis=2) > 128
    else:
        watermark_binary = watermark_resized > 128
    
    # DCT pada host image (block-based)
    block_size = 8
    h, w = image_gray.shape
    image_watermarked = image_gray.copy().astype(np.float64)
    
    watermark_flat = watermark_binary.flatten()
    watermark_idx = 0
    
    for i in range(0, h - block_size, block_size):
        for j in range(0, w - block_size, block_size):
            if watermark_idx >= len(watermark_flat):
                break
            
            block = image_gray[i:i+block_size, j:j+block_size].astype(np.float64)
            try:
                # Try with norm parameter (scipy.fft or newer scipy.fftpack)
                block_dct = dct(dct(block, axis=0, norm='ortho'), axis=1, norm='ortho')
            except TypeError:
                # Fallback for older scipy.fftpack without norm parameter
                block_dct = dct(dct(block, axis=0), axis=1)
                # Normalize manually
                block_dct = block_dct / (block_size * 2)
            
            # Embed watermark bit di mid-frequency coefficient
            watermark_bit = watermark_flat[watermark_idx % len(watermark_flat)]
            if watermark_bit:
                block_dct[3, 3] += alpha * abs(block_dct[3, 3])
            
            # Inverse DCT
            try:
                block_idct = idct(idct(block_dct, axis=0, norm='ortho'), axis=1, norm='ortho')
            except TypeError:
                # Fallback for older scipy.fftpack
                block_dct_normalized = block_dct * (block_size * 2)
                block_idct = idct(idct(block_dct_normalized, axis=0), axis=1)
            image_watermarked[i:i+block_size, j:j+block_size] = block_idct
            
            watermark_idx += 1
    
    # Normalize dan convert kembali
    image_watermarked = np.clip(image_watermarked, 0, 255).astype(np.uint8)
    
    # Jika original image adalah RGB, gabungkan kembali
    if len(image_array.shape) == 3:
        result = np.zeros_like(image_array)
        for i in range(3):
            result[:, :, i] = image_watermarked
        return result
    else:
        return image_watermarked


def embed_watermark_hybrid(image_array, watermark_array, method='dwt_svd_lsb', alpha=0.1):
    """
    Hybrid watermarking: Kombinasi DWT+SVD + LSB untuk robust dan invisible watermarking
    """
    if method == 'dwt_svd_lsb':
        # Step 1: Embed dengan DWT+SVD (robust)
        if DWT_AVAILABLE:
            try:
                image_dwt = embed_watermark_dwt_svd(image_array, watermark_array, alpha)
            except:
                image_dwt = image_array
        else:
            image_dwt = image_array
        
        # Step 2: Embed dengan LSB (invisible, required)
        image_final = embed_watermark_lsb(image_dwt, watermark_array)
        return image_final
    
    elif method == 'dct_lsb':
        # DCT + LSB
        if DCT_AVAILABLE:
            try:
                image_dct = embed_watermark_dct(image_array, watermark_array, alpha)
            except:
                image_dct = image_array
        else:
            image_dct = image_array
        
        image_final = embed_watermark_lsb(image_dct, watermark_array)
        return image_final
    
    elif method == 'lsb':
        # Hanya LSB (fallback)
        return embed_watermark_lsb(image_array, watermark_array)
    
    elif method == 'dwt_svd':
        # Hanya DWT+SVD
        if not DWT_AVAILABLE:
            raise ImportError("PyWavelets diperlukan untuk DWT")
        return embed_watermark_dwt_svd(image_array, watermark_array, alpha)
    
    elif method == 'dct':
        # Hanya DCT
        if not DCT_AVAILABLE:
            raise ImportError("scipy atau numpy diperlukan untuk DCT")
        return embed_watermark_dct(image_array, watermark_array, alpha)
    
    else:
        # Default: LSB saja
        return embed_watermark_lsb(image_array, watermark_array)


# ==================== FUNGSI UTILITAS ====================

def calculate_position(base, wm, position, margin=20):
    if position == "top-left":
        return margin, margin
    elif position == "top-center":
        return (base.width - wm.width) // 2, margin
    elif position == "top-right":
        return base.width - wm.width - margin, margin
    elif position == "center":
        return (base.width - wm.width) // 2, (base.height - wm.height) // 2
    elif position == "bottom-left":
        return margin, base.height - wm.height - margin
    elif position == "bottom-center":
        return (base.width - wm.width) // 2, base.height - wm.height - margin
    elif position == "bottom-right":
        return base.width - wm.width - margin, base.height - wm.height - margin
    else:
        return (base.width - wm.width) // 2, (base.height - wm.height) // 2


def get_watermark_image(watermark_file):
    """Get watermark image from file object or create default"""
    if watermark_file and watermark_file.filename:
        watermark_file.seek(0)
        wm = Image.open(watermark_file).convert("RGBA")
        watermark_file.seek(0)
        return wm
    else:
        return Image.new("RGBA", (300, 100), (255, 255, 255, 128))


def apply_watermark_to_image(image, watermark_file, opacity, scale, position, method='dwt_svd_lsb', alpha=0.1, add_visual_overlay=True):
    """
    Apply watermark to a PIL Image object menggunakan algoritma kriptografi modern
    
    Args:
        image: PIL Image object
        watermark_file: Watermark file object
        opacity: Opacity level (0-100)
        scale: Scale percentage (10-200)
        position: Position string
        method: Watermarking method ('dwt_svd_lsb', 'dct_lsb', etc.)
        alpha: Strength factor for embedding
        add_visual_overlay: Jika True, tambahkan overlay visual (untuk download). 
                           Jika False, hanya embedding kriptografi (untuk preview akurat)
    """
    wm = get_watermark_image(watermark_file)

    # Resize & opacity
    wm = wm.resize((
        int(wm.width * scale / 100),
        int(wm.height * scale / 100)
    ))
    wm.putalpha(opacity * 255 // 100)

    # Hitung posisi
    x, y = calculate_position(image, wm, position)

    # Convert ke numpy array untuk processing
    image_array = np.array(image.convert("RGB"))
    watermark_array = np.array(wm.convert("RGB"))
    
    # Extract region untuk embedding
    h, w = image_array.shape[:2]
    wm_h, wm_w = watermark_array.shape[:2]
    
    # Pastikan watermark tidak melebihi image
    if x + wm_w > w:
        wm_w = w - x
        watermark_array = watermark_array[:, :wm_w]
    if y + wm_h > h:
        wm_h = h - y
        watermark_array = watermark_array[:wm_h, :]
    
    # Extract region dari image
    region = image_array[y:y+wm_h, x:x+wm_w].copy()
    
    # Apply cryptographic watermarking
    try:
        watermarked_region = embed_watermark_hybrid(region, watermark_array, method=method, alpha=alpha)
        
        # Paste kembali ke image
        image_array[y:y+wm_h, x:x+wm_w] = watermarked_region
        
        # Convert kembali ke PIL Image
        result_image = Image.fromarray(image_array.astype(np.uint8))
        
        # Overlay watermark visual (hanya jika add_visual_overlay=True)
        if add_visual_overlay:
            wm_overlay = wm.copy()
            result_image.paste(wm_overlay, (x, y), wm_overlay)
        
        return result_image
    except Exception as e:
        # Fallback ke metode tradisional jika algoritma gagal
        print(f"Warning: Cryptographic watermarking failed, using traditional method: {e}")
        if add_visual_overlay:
            image.paste(wm, (x, y), wm)
        return image


def apply_watermark_to_pdf_page(page_image, watermark_file, opacity, scale, position, method='dwt_svd_lsb', alpha=0.1, add_visual_overlay=True):
    """
    Apply watermark ke satu halaman PDF (PIL Image) dengan algoritma kriptografi
    
    Args:
        page_image: PIL Image dari halaman PDF
        watermark_file: Watermark file object
        opacity: Opacity level (0-100)
        scale: Scale percentage (10-200)
        position: Position string
        method: Watermarking method
        alpha: Strength factor
        add_visual_overlay: Jika True, tambahkan overlay visual
    """
    wm = get_watermark_image(watermark_file)
    wm = wm.resize((
        int(wm.width * scale / 100),
        int(wm.height * scale / 100)
    ))
    wm.putalpha(opacity * 255 // 100)
    
    x, y = calculate_position(page_image, wm, position)
    
    # Convert ke numpy array
    page_array = np.array(page_image.convert("RGB"))
    watermark_array = np.array(wm.convert("RGB"))
    
    h, w = page_array.shape[:2]
    wm_h, wm_w = watermark_array.shape[:2]
    
    if x + wm_w > w:
        wm_w = w - x
        watermark_array = watermark_array[:, :wm_w]
    if y + wm_h > h:
        wm_h = h - y
        watermark_array = watermark_array[:wm_h, :]
    
    region = page_array[y:y+wm_h, x:x+wm_w].copy()
    
    try:
        watermarked_region = embed_watermark_hybrid(region, watermark_array, method=method, alpha=alpha)
        page_array[y:y+wm_h, x:x+wm_w] = watermarked_region
        page_result = Image.fromarray(page_array.astype(np.uint8))
        
        if add_visual_overlay:
            wm_overlay = wm.copy()
            page_result.paste(wm_overlay, (x, y), wm_overlay)
        
        return page_result
    except Exception as e:
        print(f"Warning: Cryptographic watermarking failed, using traditional method: {e}")
        if add_visual_overlay:
            page_image.paste(wm, (x, y), wm)
        return page_image


def apply_watermark_pdf_without_poppler(file_path, watermark_file, opacity, scale, position, output_path, method='dwt_svd_lsb', alpha=0.1):
    """Alternative PDF watermarking using PyPDF2 + reportlab"""
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter, A4
    from PyPDF2 import PdfReader, PdfWriter
    from reportlab.lib.utils import ImageReader
    
    reader = PdfReader(file_path)
    writer = PdfWriter()
    
    wm = get_watermark_image(watermark_file)
    wm = wm.resize((
        int(wm.width * scale / 100),
        int(wm.height * scale / 100)
    ))
    wm.putalpha(opacity * 255 // 100)
    
    temp_wm_path = file_path.replace(".pdf", "_temp_wm.png")
    wm.save(temp_wm_path, "PNG")
    
    first_page = reader.pages[0]
    page_width = float(first_page.mediabox.width)
    page_height = float(first_page.mediabox.height)
    
    wm_width = wm.width
    wm_height = wm.height
    margin = 20
    
    if position == "top-left":
        x, y = margin, page_height - wm_height - margin
    elif position == "top-center":
        x, y = (page_width - wm_width) // 2, page_height - wm_height - margin
    elif position == "top-right":
        x, y = page_width - wm_width - margin, page_height - wm_height - margin
    elif position == "center":
        x, y = (page_width - wm_width) // 2, (page_height - wm_height) // 2
    elif position == "bottom-left":
        x, y = margin, margin
    elif position == "bottom-center":
        x, y = (page_width - wm_width) // 2, margin
    elif position == "bottom-right":
        x, y = page_width - wm_width - margin, margin
    else:
        x, y = (page_width - wm_width) // 2, (page_height - wm_height) // 2
    
    for page_num, page in enumerate(reader.pages):
        temp_pdf = io.BytesIO()
        c = canvas.Canvas(temp_pdf, pagesize=(page_width, page_height))
        c.drawImage(temp_wm_path, x, y, width=wm_width, height=wm_height, mask='auto', preserveAspectRatio=True)
        c.save()
        
        temp_pdf.seek(0)
        watermark_pdf = PdfReader(temp_pdf)
        watermark_page = watermark_pdf.pages[0]
        page.merge_page(watermark_page)
        writer.add_page(page)
    
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)
    
    try:
        os.remove(temp_wm_path)
    except:
        pass
    
    return output_path


def apply_watermark(file_path, watermark_file, opacity, scale, position, method='dwt_svd_lsb', alpha=0.1):
    """
    Apply watermark dengan algoritma kriptografi modern
    method: 'dwt_svd_lsb' (default, recommended), 'dct_lsb', 'lsb', 'dwt_svd', 'dct'
    alpha: strength factor untuk embedding (0.01 - 0.5, default 0.1)
    """
    ext = os.path.splitext(file_path)[1].lower()
    out = file_path.replace(ext, f"_wm{ext}")

    # Handle PDF files
    if ext == ".pdf":
        if not REPORTLAB_AVAILABLE:
            raise ImportError("reportlab dan PyPDF2 diperlukan untuk PDF watermarking. Install dengan: pip install reportlab PyPDF2")
        
        if PDF_AVAILABLE:
            try:
                if POPPLER_PATH:
                    pages = convert_from_path(file_path, dpi=200, poppler_path=POPPLER_PATH)
                else:
                    pages = convert_from_path(file_path, dpi=200)
                
                wm = get_watermark_image(watermark_file)
                wm = wm.resize((
                    int(wm.width * scale / 100),
                    int(wm.height * scale / 100)
                ))
                wm.putalpha(opacity * 255 // 100)
                
                watermarked_pages = []
                for page in pages:
                    page_rgba = page.convert("RGBA")
                    x, y = calculate_position(page_rgba, wm, position)
                    
                    # Apply cryptographic watermarking
                    page_array = np.array(page_rgba.convert("RGB"))
                    watermark_array = np.array(wm.convert("RGB"))
                    
                    h, w = page_array.shape[:2]
                    wm_h, wm_w = watermark_array.shape[:2]
                    
                    if x + wm_w > w:
                        wm_w = w - x
                        watermark_array = watermark_array[:, :wm_w]
                    if y + wm_h > h:
                        wm_h = h - y
                        watermark_array = watermark_array[:wm_h, :]
                    
                    region = page_array[y:y+wm_h, x:x+wm_w].copy()
                    
                    try:
                        watermarked_region = embed_watermark_hybrid(region, watermark_array, method=method, alpha=alpha)
                        page_array[y:y+wm_h, x:x+wm_w] = watermarked_region
                        page_result = Image.fromarray(page_array.astype(np.uint8))
                        wm_overlay = wm.copy()
                        page_result.paste(wm_overlay, (x, y), wm_overlay)
                        watermarked_pages.append(page_result.convert("RGB"))
                    except:
                        page_rgba.paste(wm, (x, y), wm)
                        watermarked_pages.append(page_rgba.convert("RGB"))
                
                watermarked_pages[0].save(out, "PDF", resolution=200.0, save_all=True, append_images=watermarked_pages[1:])
                return out
                
            except Exception as e:
                error_msg = str(e)
                if "poppler" in error_msg.lower() or "PDFInfoNotInstalledError" in str(type(e).__name__):
                    print("Poppler not available, using alternative PDF watermarking method...")
                    return apply_watermark_pdf_without_poppler(file_path, watermark_file, opacity, scale, position, out, method, alpha)
                raise
        
        return apply_watermark_pdf_without_poppler(file_path, watermark_file, opacity, scale, position, out, method, alpha)

    elif ext == ".docx":
        raise ValueError("File DOCX tidak didukung. Silakan upload file JPG, PNG, atau PDF.")

    # Handle image files (JPG, PNG, etc.)
    else:
        base = Image.open(file_path).convert("RGBA")
        # Untuk download, gunakan visual overlay (default add_visual_overlay=True)
        base = apply_watermark_to_image(base, watermark_file, opacity, scale, position, method, alpha, add_visual_overlay=True)

        if ext in [".jpg", ".jpeg"]:
            base = base.convert("RGB")

        base.save(out)
        return out
