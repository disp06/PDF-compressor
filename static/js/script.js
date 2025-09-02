const dropArea = document.getElementById('drop-area');
const fileInput = document.getElementById('file-input');
const status = document.getElementById('status');
const compressionOptions = document.getElementById('compression-options');
const downloadSection = document.getElementById('download-section');
const downloadLink = document.getElementById('download-link');

let uploadedFilename = '';

dropArea.addEventListener('click', () => fileInput.click());

dropArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropArea.classList.add('dragover');
});

dropArea.addEventListener('dragleave', () => {
    dropArea.classList.remove('dragover');
});

dropArea.addEventListener('drop', (e) => {
    e.preventDefault();
    dropArea.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    handleFile(file);
});

fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    handleFile(file);
});

function handleFile(file) {
    if (!file) return;
    status.textContent = 'Uploading...';
    const formData = new FormData();
    formData.append('file', file);
    
    fetch('/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            status.textContent = data.error;
            return;
        }
        uploadedFilename = data.filename;
        status.textContent = 'File uploaded successfully!';
        compressionOptions.style.display = 'block';
    })
    .catch(() => {
        status.textContent = 'Upload failed!';
    });
}

function compress(level) {
    status.textContent = 'Compressing...';
    fetch(`/compress/${uploadedFilename}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: `compression_level=${level}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            status.textContent = data.error;
            return;
        }
        status.textContent = 'Compression complete!';
        downloadSection.style.display = 'block';
        downloadLink.href = `/download/${data.compressed_filename}`;
        downloadLink.onclick = () => {
            setTimeout(() => cleanup(uploadedFilename), 1000);
        };
    })
    .catch(() => {
        status.textContent = 'Compression failed!';
    });
}

function cleanup(filename) {
    fetch(`/cleanup/${filename}`)
        .then(() => {
            compressionOptions.style.display = 'none';
            downloadSection.style.display = 'none';
            status.textContent = 'Ready to upload another PDF';
            uploadedFilename = '';
            fileInput.value = '';
        });
}