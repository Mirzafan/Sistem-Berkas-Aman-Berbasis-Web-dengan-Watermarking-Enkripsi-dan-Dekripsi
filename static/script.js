document.addEventListener("DOMContentLoaded", () => {

    // Tab functionality
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabContents = document.querySelectorAll('.tab-content');

    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetTab = button.getAttribute('data-tab');
            
            // Remove active class from all tabs and contents
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Add active class to clicked tab and corresponding content
            button.classList.add('active');
            document.getElementById(`${targetTab}-tab`).classList.add('active');
        });
    });

    // Watermark form elements
    const watermarkForm = document.getElementById('watermark-form');
    const fileInput = watermarkForm ? watermarkForm.querySelector('input[name="file"]') : null;
    const wmInput = watermarkForm ? watermarkForm.querySelector('input[name="watermark"]') : null;
    const opacitySlider = watermarkForm ? watermarkForm.querySelector('input[name="opacity"]') : null;
    const scaleSlider = watermarkForm ? watermarkForm.querySelector('input[name="scale"]') : null;
    const positionSelect = watermarkForm ? watermarkForm.querySelector('select[name="position"]') : null;
    const alphaSlider = watermarkForm ? watermarkForm.querySelector('input[name="alpha"]') : null;
    const alphaValue = document.getElementById('alpha-value');

    const previewImg = document.getElementById("previewImage");
    const previewPDF = document.getElementById("previewPDF");
    const previewWm = document.getElementById("previewWatermark");
    
    // State untuk preview akurat
    let currentFile = null;
    let currentWatermark = null;
    let previewTimeout = null;

    // Encryption/Decryption form handlers
    const encryptForm = document.getElementById('encrypt-form');
    const decryptForm = document.getElementById('decrypt-form');
    const encryptFileInput = document.getElementById('encrypt-file-input');
    const decryptFileInput = document.getElementById('decrypt-file-input');

    // Preview elements for encrypt
    const previewEncryptOriginalImage = document.getElementById('previewEncryptOriginalImage');
    const previewEncryptOriginalPDF = document.getElementById('previewEncryptOriginalPDF');
    const previewEncryptEncrypted = document.getElementById('previewEncryptEncrypted');
    const previewEncryptPlaceholder = document.getElementById('previewEncryptPlaceholder');

    // Preview elements for decrypt
    const previewDecryptEncrypted = document.getElementById('previewDecryptEncrypted');
    const previewDecryptDecryptedImage = document.getElementById('previewDecryptDecryptedImage');
    const previewDecryptDecryptedPDF = document.getElementById('previewDecryptDecryptedPDF');
    const previewDecryptPlaceholder = document.getElementById('previewDecryptPlaceholder');


    // Function to visualize encrypted file (corrupted/cannot read)
    function visualizeEncryptedFile(file, canvasElement, placeholderElement) {
        const fileName = file.name.toLowerCase();
        const fileType = file.type;

        // Hide all other previews
        if (placeholderElement.id.includes('Encrypt')) {
            previewEncryptOriginalImage.style.display = 'none';
            previewEncryptOriginalPDF.style.display = 'none';
        } else {
            previewDecryptDecryptedImage.style.display = 'none';
            previewDecryptDecryptedPDF.style.display = 'none';
        }

        // Hide placeholder
        placeholderElement.style.display = 'none';
        canvasElement.style.display = 'block';
        canvasElement.style.position = 'absolute';
        canvasElement.style.top = '0';
        canvasElement.style.left = '0';
        canvasElement.style.zIndex = '10';

        const reader = new FileReader();
        reader.onload = function(e) {
            const arrayBuffer = e.target.result;
            const uint8Array = new Uint8Array(arrayBuffer);
            
            // Create canvas
            const canvas = canvasElement;
            const ctx = canvas.getContext('2d');
            const box = canvas.parentElement;
            const width = box.clientWidth;
            const height = box.clientHeight;
            canvas.width = width;
            canvas.height = height;

            // Fill with dark background
            ctx.fillStyle = '#1a1a1a';
            ctx.fillRect(0, 0, width, height);

            // Draw encrypted data visualization (noise pattern)
            const pixelSize = 4;
            const cols = Math.floor(width / pixelSize);
            const rows = Math.floor(height / pixelSize);
            
            for (let y = 0; y < rows; y++) {
                for (let x = 0; x < cols; x++) {
                    const index = (y * cols + x) % uint8Array.length;
                    const value = uint8Array[index];
                    const gray = value % 256;
                    ctx.fillStyle = `rgb(${gray}, ${gray}, ${gray})`;
                    ctx.fillRect(x * pixelSize, y * pixelSize, pixelSize, pixelSize);
                }
            }

            // Add lock icon overlay
            ctx.fillStyle = 'rgba(37, 99, 235, 0.8)';
            ctx.font = 'bold 48px Arial';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText('🔒', width / 2, height / 2 - 20);
            
            ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
            ctx.font = '14px Arial';
            ctx.fillText('TERENKRIPSI', width / 2, height / 2 + 20);
            
            // Add file type indicator
            if (fileName.endsWith('.pdf') || fileName.includes('pdf')) {
                ctx.fillStyle = 'rgba(255, 255, 255, 0.6)';
                ctx.font = '12px Arial';
                ctx.fillText('PDF', width / 2, height / 2 + 40);
            } else if (fileName.endsWith('.docx') || fileName.includes('docx')) {
                ctx.fillStyle = 'rgba(255, 255, 255, 0.6)';
                ctx.font = '12px Arial';
                ctx.fillText('DOCX', width / 2, height / 2 + 40);
            }
        };
        reader.readAsArrayBuffer(file);
    }

    // Preview handler for encrypt file
    if (encryptFileInput) {
        encryptFileInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (!file) {
                previewEncryptOriginalImage.style.display = 'none';
                previewEncryptOriginalPDF.style.display = 'none';
                previewEncryptEncrypted.style.display = 'none';
                previewEncryptPlaceholder.style.display = 'flex';
                return;
            }

            const fileName = file.name.toLowerCase();
            const fileType = file.type;

            // Hide all previews first
            previewEncryptOriginalImage.style.display = 'none';
            previewEncryptOriginalPDF.style.display = 'none';
            previewEncryptEncrypted.style.display = 'none';
            previewEncryptPlaceholder.style.display = 'none';

            // Show original file preview
            if (fileName.endsWith('.jpg') || fileName.endsWith('.jpeg') || fileName.endsWith('.png') || fileType.startsWith('image/')) {
                previewEncryptOriginalImage.style.display = 'block';
                previewEncryptOriginalImage.src = URL.createObjectURL(file);
            } else if (fileName.endsWith('.pdf') || fileType === 'application/pdf') {
                previewEncryptOriginalPDF.style.display = 'block';
                previewEncryptOriginalPDF.src = URL.createObjectURL(file);
            } else {
                previewEncryptPlaceholder.style.display = 'flex';
                previewEncryptPlaceholder.textContent = `Format file tidak didukung.\nHanya JPG, PNG, dan PDF yang didukung.`;
            }
        });
    }

    // Preview handler for decrypt - show encrypted file visualization
    if (decryptFileInput) {
        decryptFileInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (!file) {
                previewDecryptEncrypted.style.display = 'none';
                previewDecryptDecryptedImage.style.display = 'none';
                previewDecryptDecryptedPDF.style.display = 'none';
                previewDecryptDecryptedDOCX.style.display = 'none';
                previewDecryptPlaceholder.style.display = 'flex';
                return;
            }

            // Hide all previews
            previewDecryptDecryptedImage.style.display = 'none';
            previewDecryptDecryptedPDF.style.display = 'none';
            previewDecryptPlaceholder.style.display = 'none';

            // Show encrypted file visualization
            visualizeEncryptedFile(file, previewDecryptEncrypted, previewDecryptPlaceholder);
        });
    }

    // Update decrypt preview after successful decryption
    function updateDecryptPreview(blob, filename) {
        const fileName = filename.toLowerCase();
        
        // Hide encrypted visualization and placeholder
        previewDecryptEncrypted.style.display = 'none';
        previewDecryptPlaceholder.style.display = 'none';
        previewDecryptDecryptedImage.style.display = 'none';
        previewDecryptDecryptedPDF.style.display = 'none';

        const url = URL.createObjectURL(blob);

        if (fileName.endsWith('.jpg') || fileName.endsWith('.jpeg') || fileName.endsWith('.png')) {
            previewDecryptDecryptedImage.style.display = 'block';
            previewDecryptDecryptedImage.src = url;
        } else if (fileName.endsWith('.pdf')) {
            previewDecryptDecryptedPDF.style.display = 'block';
            previewDecryptDecryptedPDF.src = url;
        } else {
            previewDecryptPlaceholder.style.display = 'flex';
            previewDecryptPlaceholder.textContent = `File didekripsi:\n${filename}`;
        }
    }

    if (encryptForm) {
        encryptForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(encryptForm);
            const password = formData.get('password');
            
            if (!password) {
                showError(encryptForm, 'Password diperlukan untuk enkripsi');
                return;
            }

            try {
                const response = await fetch('/', {
                    method: 'POST',
                    body: formData
                });

                if (response.ok) {
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    const filename = response.headers.get('Content-Disposition')?.split('filename=')[1]?.replace(/"/g, '') || 'encrypted.enc';
                    a.href = url;
                    a.download = filename;
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(url);
                    document.body.removeChild(a);
                    hideError(encryptForm);
                    
                    // Hide original preview and show encrypted visualization
                    previewEncryptOriginalImage.style.display = 'none';
                    previewEncryptOriginalPDF.style.display = 'none';
                    
                    // Update encrypted visualization with the actual encrypted file
                    const encryptedFile = new File([blob], filename, { type: 'application/octet-stream' });
                    visualizeEncryptedFile(encryptedFile, previewEncryptEncrypted, previewEncryptPlaceholder);
                } else {
                    const error = await response.json();
                    showError(encryptForm, error.error || 'Gagal melakukan enkripsi');
                }
            } catch (error) {
                showError(encryptForm, 'Terjadi kesalahan: ' + error.message);
            }
        });
    }

    if (decryptForm) {
        decryptForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(decryptForm);
            const password = formData.get('password');
            
            if (!password) {
                showError(decryptForm, 'Password diperlukan untuk dekripsi');
                return;
            }

            try {
                const response = await fetch('/', {
                    method: 'POST',
                    body: formData
                });

                if (response.ok) {
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    const filename = response.headers.get('Content-Disposition')?.split('filename=')[1]?.replace(/"/g, '') || 'decrypted';
                    a.href = url;
                    a.download = filename;
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(url);
                    document.body.removeChild(a);
                    hideError(decryptForm);
                    
                    // Update preview with decrypted file
                    updateDecryptPreview(blob, filename);
                } else {
                    const error = await response.json();
                    showError(decryptForm, error.error || 'Gagal melakukan dekripsi');
                }
            } catch (error) {
                showError(decryptForm, 'Terjadi kesalahan: ' + error.message);
            }
        });
    }

    function showError(form, message) {
        let errorDiv = form.querySelector('.error-message');
        if (!errorDiv) {
            errorDiv = document.createElement('div');
            errorDiv.className = 'error-message';
            form.insertBefore(errorDiv, form.firstChild);
        }
        errorDiv.textContent = message;
        errorDiv.classList.add('show');
    }

    function hideError(form) {
        const errorDiv = form.querySelector('.error-message');
        if (errorDiv) {
            errorDiv.classList.remove('show');
        }
    }

    /* ================= FILE LOAD WITH TYPE DETECTION ================= */
    if (fileInput) {
        fileInput.addEventListener("change", e => {
        const file = e.target.files[0];
        if (!file) return;
        
        currentFile = file; // Store for accurate preview

        const fileName = file.name.toLowerCase();
        const fileType = file.type;

        // Hide all previews first
        previewImg.style.display = "none";
        previewPDF.style.display = "none";

        // Show appropriate preview based on file type
        if (fileName.endsWith('.jpg') || fileName.endsWith('.jpeg') || fileName.endsWith('.png') || fileType.startsWith('image/')) {
            // Image preview
            previewImg.style.display = "block";
            previewImg.src = URL.createObjectURL(file);
            
            // Generate accurate preview after image loads (jika ada watermark)
            previewImg.onload = () => {
                if (currentWatermark) {
                    // Jika sudah ada watermark, langsung generate preview akurat
                    generateAccuratePreview(true);
                } else {
                    // Jika belum ada watermark, tampilkan preview visual
                    if (previewWm) previewWm.style.display = "block";
                }
            };
        } else if (fileName.endsWith('.pdf') || fileType === 'application/pdf') {
            // PDF preview - akan generate accurate preview jika ada watermark
            previewPDF.style.display = "block";
            previewPDF.src = URL.createObjectURL(file);
            previewWm.style.display = "block";
            // Update position for PDF (use box dimensions)
            setTimeout(() => updatePositionForPDF(positionSelect.value), 100);
            // Generate accurate preview setelah PDF load (jika ada watermark)
            if (currentWatermark) {
                setTimeout(() => generateAccuratePreview(true), 500);
            }
        }
        });
    }

    if (wmInput) {
        wmInput.addEventListener("change", e => {
            const file = e.target.files[0];
            currentWatermark = file; // Store for accurate preview
            if (file && previewWm) {
                previewWm.src = URL.createObjectURL(file);
                // Generate accurate preview immediately when watermark is uploaded/changed
                if (currentFile) {
                    // Immediate = true untuk langsung generate tanpa debounce panjang
                    generateAccuratePreview(true);
                }
            } else {
                // Jika watermark dihapus, reset ke preview visual
                currentWatermark = null;
                if (previewWm) previewWm.style.display = 'block';
            }
        });
    }

    /* ================= GENERATE ACCURATE PREVIEW ================= */
    function generateAccuratePreview(immediate = false) {
        // Clear previous timeout
        if (previewTimeout) {
            clearTimeout(previewTimeout);
        }
        
        // Jika immediate, langsung generate tanpa debounce (untuk watermark upload)
        const delay = immediate ? 100 : 500;
        
        previewTimeout = setTimeout(async () => {
            if (!currentFile || !previewImg || previewImg.style.display === "none") {
                return;
            }
            
            const fileName = currentFile.name.toLowerCase();
            // Support untuk image files dan PDF
            const isImage = fileName.endsWith('.jpg') || fileName.endsWith('.jpeg') || fileName.endsWith('.png');
            const isPDF = fileName.endsWith('.pdf');
            
            if (!isImage && !isPDF) {
                return;
            }
            
            // Jika tidak ada watermark, gunakan preview visual biasa
            if (!currentWatermark) {
                if (previewWm) previewWm.style.display = 'block';
                return;
            }
            
            try {
                // Show loading indicator
                const previewBox = document.querySelector('.preview-box');
                let loadingDiv = document.getElementById('preview-loading');
                if (!loadingDiv && previewBox) {
                    loadingDiv = document.createElement('div');
                    loadingDiv.id = 'preview-loading';
                    loadingDiv.style.cssText = 'position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); color: #2563eb; font-size: 14px; z-index: 100; background: rgba(45, 45, 45, 0.9); padding: 12px 20px; border-radius: 8px; border: 1px solid #2563eb;';
                    loadingDiv.innerHTML = '⏳ Generating accurate preview...';
                    previewBox.appendChild(loadingDiv);
                } else if (loadingDiv) {
                    loadingDiv.style.display = 'block';
                }
                
                // Prepare form data
                const formData = new FormData();
                formData.append('file', currentFile);
                formData.append('watermark', currentWatermark); // Pastikan watermark selalu ada
                formData.append('opacity', opacitySlider ? opacitySlider.value : 60);
                formData.append('scale', scaleSlider ? scaleSlider.value : 100);
                formData.append('position', positionSelect ? positionSelect.value : 'center');
                formData.append('method', document.getElementById('method-select') ? document.getElementById('method-select').value : 'dwt_svd_lsb');
                formData.append('alpha', alphaSlider ? alphaSlider.value : 0.1);
                
                // Call preview endpoint
                const response = await fetch('/preview', {
                    method: 'POST',
                    body: formData
                });
                
                // Remove loading indicator
                const loading = document.getElementById('preview-loading');
                if (loading) loading.remove();
                
                if (response.ok) {
                    const data = await response.json();
                    if (data.success && data.image) {
                        // Update preview dengan hasil watermarking yang akurat
                        if (isPDF) {
                            // Untuk PDF, update iframe atau image preview
                            if (previewPDF) {
                                previewPDF.style.display = 'none';
                            }
                            previewImg.style.display = 'block';
                            previewImg.src = data.image;
                        } else {
                            // Untuk image
                            previewImg.src = data.image;
                        }
                        // Hide watermark overlay karena sudah ter-embed dengan algoritma kriptografi
                        if (previewWm) previewWm.style.display = 'none';
                    } else {
                        // Fallback jika tidak ada image
                        if (previewWm) previewWm.style.display = 'block';
                    }
                } else {
                    const errorData = await response.json().catch(() => ({}));
                    console.error('Preview error:', errorData);
                    // Fallback ke preview visual jika preview endpoint gagal
                    if (previewWm) previewWm.style.display = 'block';
                }
            } catch (error) {
                console.error('Error generating preview:', error);
                // Fallback ke preview visual
                if (previewWm) previewWm.style.display = 'block';
                const loading = document.getElementById('preview-loading');
                if (loading) loading.remove();
            }
        }, delay);
    }

    /* ================= OPACITY ================= */
    if (opacitySlider && previewWm) {
        opacitySlider.addEventListener("input", () => {
            previewWm.style.opacity = opacitySlider.value / 100;
            generateAccuratePreview();
        });
    }

    /* ================= SCALE ================= */
    if (scaleSlider && previewWm) {
        scaleSlider.addEventListener("input", () => {
            previewWm.style.width = scaleSlider.value + "%";
            generateAccuratePreview();
        });
    }

    /* ================= ALPHA (STRENGTH) ================= */
    if (alphaSlider && alphaValue) {
        alphaSlider.addEventListener("input", () => {
            const value = parseFloat(alphaSlider.value).toFixed(2);
            alphaValue.textContent = value;
            generateAccuratePreview();
        });
        // Initialize value
        if (alphaSlider.value) {
            alphaValue.textContent = parseFloat(alphaSlider.value).toFixed(2);
        }
    }

    /* ================= POSITION ================= */
    function updatePosition(pos) {
        const box = document.querySelector(".preview-box");
        const img = document.getElementById("previewImage");
        const wm = document.getElementById("previewWatermark");

        if (!img || img.style.display === "none" || !img.naturalWidth) return;

        const boxW = box.clientWidth;
        const boxH = box.clientHeight;

        const imgRatio = img.naturalWidth / img.naturalHeight;
        const boxRatio = boxW / boxH;

        let imgW, imgH, offsetX, offsetY;

        if (imgRatio > boxRatio) {
            imgW = boxW;
            imgH = boxW / imgRatio;
            offsetX = 0;
            offsetY = (boxH - imgH) / 2;
        } else {
            imgH = boxH;
            imgW = boxH * imgRatio;
            offsetY = 0;
            offsetX = (boxW - imgW) / 2;
        }

        const margin = 8;
        wm.style.transform = "";

        switch (pos) {
            case "top-left":
                wm.style.left = offsetX + margin + "px";
                wm.style.top = offsetY + margin + "px";
                break;

            case "top-right":
                wm.style.left = offsetX + imgW - wm.offsetWidth - margin + "px";
                wm.style.top = offsetY + margin + "px";
                break;

            case "bottom-left":
                wm.style.left = offsetX + margin + "px";
                wm.style.top = offsetY + imgH - wm.offsetHeight - margin + "px";
                break;

            case "bottom-right":
                wm.style.left = offsetX + imgW - wm.offsetWidth - margin + "px";
                wm.style.top = offsetY + imgH - wm.offsetHeight - margin + "px";
                break;

            default: // center
                wm.style.left = offsetX + (imgW - wm.offsetWidth) / 2 + "px";
                wm.style.top = offsetY + (imgH - wm.offsetHeight) / 2 + "px";
        }
    }

    function updatePositionForPDF(pos) {
        const box = document.querySelector(".preview-box");
        const wm = document.getElementById("previewWatermark");

        if (!wm || wm.style.display === "none") return;

        const boxW = box.clientWidth;
        const boxH = box.clientHeight;
        const margin = 8;

        wm.style.transform = "";

        switch (pos) {
            case "top-left":
                wm.style.left = margin + "px";
                wm.style.top = margin + "px";
                break;

            case "top-right":
                wm.style.left = (boxW - wm.offsetWidth - margin) + "px";
                wm.style.top = margin + "px";
                break;

            case "bottom-left":
                wm.style.left = margin + "px";
                wm.style.top = (boxH - wm.offsetHeight - margin) + "px";
                break;

            case "bottom-right":
                wm.style.left = (boxW - wm.offsetWidth - margin) + "px";
                wm.style.top = (boxH - wm.offsetHeight - margin) + "px";
                break;

            default: // center
                wm.style.left = ((boxW - wm.offsetWidth) / 2) + "px";
                wm.style.top = ((boxH - wm.offsetHeight) / 2) + "px";
        }
    }

    if (previewImg) {
        previewImg.onload = () => {
            if (previewImg.style.display !== "none" && positionSelect) {
                updatePosition(positionSelect.value);
            }
        };
    }

    /* dropdown berubah */
    if (positionSelect) {
        positionSelect.addEventListener("change", e => {
            const fileName = fileInput?.files[0]?.name.toLowerCase() || "";
            if (fileName.endsWith('.pdf')) {
                updatePositionForPDF(e.target.value);
            } else {
                updatePosition(e.target.value);
                generateAccuratePreview();
            }
        });
    }
    
    // Method select change
    const methodSelect = document.getElementById('method-select');
    if (methodSelect) {
        methodSelect.addEventListener("change", () => {
            generateAccuratePreview();
        });
    }

});
