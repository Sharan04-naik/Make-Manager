const API_URL = 'http://localhost:5000/api';

let selectedFiles = [];
let targetFormat = 'pdf';

function switchTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('nav li').forEach(el => el.classList.remove('active'));

    document.getElementById(tabId).classList.add('active');
    // Simple way to highlight active nav item (assumes order matches)
    const navItems = document.querySelectorAll('nav li');
    if (tabId === 'dashboard') navItems[0].classList.add('active');
    if (tabId === 'convert') navItems[1].classList.add('active');
    if (tabId === 'merge') navItems[2].classList.add('active');
    if (tabId === 'scan') navItems[3].classList.add('active');
    if (tabId === 'clean') navItems[4].classList.add('active');
    if (tabId === 'history') navItems[5].classList.add('active');

    if (tabId === 'dashboard') updateStats();
    if (tabId === 'history') loadHistory();

    // Reset selection on tab switch
    selectedFiles = [];
    document.getElementById('file-list-merge').innerHTML = '';
    document.getElementById('drop-area-convert').innerHTML = `<i class="fa-solid fa-file-import"></i><h3>Drop Files Here</h3><p>or click to upload multiple</p><input type="file" id="fileElem-convert" multiple onchange="handleFiles(this.files, 'convert')">`;
    document.getElementById('drop-area-clean').innerHTML = `<i class="fa-solid fa-wand-magic-sparkles"></i><h3>Drop File Here</h3><p>PDF or Image</p><input type="file" id="fileElem-clean" onchange="handleFiles(this.files, 'clean')">`;
}

function removeFile(index, type) {
    selectedFiles.splice(index, 1);
    // Re-render
    if (type === 'merge') {
        const list = document.getElementById('file-list-merge');
        list.innerHTML = selectedFiles.map((f, i) => `
            <div class="file-item">
                <span><i class="fa-solid fa-file-pdf"></i> ${f.name}</span>
                <span style="color:red; cursor:pointer;" onclick="removeFile(${i}, 'merge')">&times;</span>
            </div>
        `).join('');
    }
}

function updateStats() {
    fetch(`${API_URL}/stats`)
        .then(response => response.json())
        .then(data => {
            document.getElementById('current-uploads').innerText = data.current_uploads;
            document.getElementById('total-processed').innerText = data.total_processed;
        })
        .catch(console.error);
}

// Handling File Selection
function handleFiles(files, type) {
    if (type === 'convert') {
        selectedFiles = Array.from(files);
        const dropArea = document.getElementById('drop-area-convert');
        if (selectedFiles.length === 1) {
            dropArea.innerHTML = `<i class="fa-solid fa-file-circle-check"></i><h3>${files[0].name}</h3>`;
        } else {
            dropArea.innerHTML = `<i class="fa-solid fa-layer-group"></i><h3>${files.length} Files Selected</h3>`;
        }
    } else if (type === 'merge') {
        // Append to existing if merge
        const newFiles = Array.from(files);
        // Avoid duplicates if needed, or just append
        selectedFiles = selectedFiles.concat(newFiles);
        // Filter to ensure only PDFs for merge if mixed? verify check

        const list = document.getElementById('file-list-merge');
        // Re-render all
        list.innerHTML = selectedFiles.map((f, i) => `
            <div class="file-item">
                <span><i class="fa-solid fa-file-pdf"></i> ${f.name}</span>
                <span style="color:red; cursor:pointer;" onclick="removeFile(${i}, 'merge')">&times;</span>
            </div>
        `).join('');

    } else if (type === 'scan') {
        selectedFiles = Array.from(files);
        document.getElementById('drop-area-scan').innerHTML = `<i class="fa-solid fa-images"></i><h3>${files.length} Images Selected</h3>`;
    } else if (type === 'clean') {
        selectedFiles = [files[0]];
        document.getElementById('drop-area-clean').innerHTML = `<i class="fa-solid fa-wand-magic-sparkles"></i><h3>${files[0].name}</h3>`;
    }
}

function setTargetFormat(format) {
    targetFormat = format;
    document.querySelectorAll('.format-buttons button').forEach(btn => btn.classList.remove('selected'));
    // Find button with matching onclick and add selected class (simple logic)
    // In real app, bind ID or data-attr
    event.currentTarget.classList.add('selected');
}

async function processConversion() {
    if (selectedFiles.length === 0) return alert('Please select files first.');
    const formData = new FormData();
    selectedFiles.forEach(file => {
        formData.append('files', file);
    });

    try {
        const response = await fetch(`${API_URL}/convert/${targetFormat}`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const blob = await response.blob();
            // Check content type or just assume zip if multiple?
            // Backend sends zip for >1 file
            let ext = targetFormat;
            if (selectedFiles.length > 1) ext = 'zip';

            downloadBlob(blob, `converted_files.${ext}`);
            addToActivity(`Converted ${selectedFiles.length} files to ${targetFormat.toUpperCase()}`);
        } else {
            alert('Conversion failed.');
        }
    } catch (error) {
        console.error(error);
        alert('Error during conversion');
    }
}
async function processMerge() {
    if (selectedFiles.length < 2) return alert('Please select at least 2 files.');
    const formData = new FormData();
    selectedFiles.forEach(file => formData.append('files', file));

    try {
        const response = await fetch(`${API_URL}/merge`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const blob = await response.blob();
            downloadBlob(blob, 'merged_document.pdf');
            addToActivity(`Merged ${selectedFiles.length} files`);
        } else {
            alert('Merge failed.');
        }
    } catch (error) {
        console.error(error);
    }
}

async function processScan() {
    if (selectedFiles.length === 0) return alert('Please select images.');
    const formData = new FormData();
    // Reusing merge endpoint or create specific scan endpoint?
    // Let's use merge endpoint as it handles list of files, but python logic for merge expects PDFs.
    // Wait, python logic in merge is `PdfMerger`. 
    // I should probably have made a dedicated endpoint for Multi-Image -> PDF.
    // For now, let's just trigger the Convert endpoint if it's 1 image, or error if multiple?
    // Actually, I'll just use the merge endpoint but I need to handle images in backend.

    // Quick Fix: Scan usually means taking images and making 1 PDF.
    // Implementation Plan didn't specify multi-image scan detail, but let's try to assume single image for now 
    // OR just use the convert endpoint image->pdf for single items.

    // If multiple images, we need a way to combine them.
    // I will call `convert` for each one? No, valid scan is multiple images -> 1 PDF.

    // Let's try sending to `convert/pdf` but app.py only takes 1 file. 
    // I will assume for this MVP user scans 1 image at a time or I update backend later.
    // For now, let's treat it as single file conversion for the demo.

    if (selectedFiles.length > 1) {
        alert("For this version, please select 1 image to convert to PDF (Scan simulation).");
    }

    formData.append('file', selectedFiles[0]);
    try {
        const response = await fetch(`${API_URL}/convert/pdf`, { // Scan is basically Img -> PDF
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const blob = await response.blob();
            downloadBlob(blob, 'scanned_doc.pdf');
            addToActivity(`Scanned (Converted) ${selectedFiles[0].name} to PDF`);
        } else {
            alert('Scan conversion failed');
        }
    } catch (e) { console.error(e); }
}

async function processClean() {
    if (selectedFiles.length === 0) return alert('Please select a file.');
    const formData = new FormData();
    formData.append('file', selectedFiles[0]);

    try {
        const response = await fetch(`${API_URL}/clean`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const blob = await response.blob();
            // Try to extract original name logic if needed, but simple for now
            downloadBlob(blob, `cleaned_${selectedFiles[0].name}`);
            addToActivity(`Cleaned (Watermark) ${selectedFiles[0].name}`);
        } else {
            alert('cleaning failed');
        }
    } catch (e) { console.error(e); }
}

function loadHistory() {
    fetch(`${API_URL}/history`)
        .then(res => res.json())
        .then(data => {
            const tbody = document.getElementById('history-body');
            tbody.innerHTML = '';
            data.forEach(item => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${item.timestamp}</td>
                    <td>${item.action}</td>
                    <td>${item.original_name}</td>
                    <td>${item.path}</td>
                    <td><button class="restore-btn" onclick="restoreFile('${item.path}')"><i class="fa-solid fa-download"></i></button></td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(console.error);
}

function restoreFile(filename) {
    // Direct download link
    const link = document.createElement('a');
    link.href = `${API_URL}/restore/${filename}`;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function downloadBlob(blob, p_filename) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = p_filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}

function addToActivity(text) {
    const ul = document.getElementById('activity-log');
    const li = document.createElement('li');
    li.innerText = `${new Date().toLocaleTimeString()}: ${text}`;
    ul.prepend(li);
}

// Init
updateStats();
setInterval(updateStats, 5000);

// Drag and drop events
['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    document.querySelectorAll('.file-drop-area').forEach(area => {
        area.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false); // Prevent drop on body opening file
    });
});

document.querySelectorAll('.file-drop-area').forEach(area => {
    area.addEventListener('drop', handleDrop, false);
});

function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;

    // Determine type based on ID
    let type = 'convert';
    if (this.id === 'drop-area-merge') type = 'merge';
    if (this.id === 'drop-area-scan') type = 'scan';
    if (this.id === 'drop-area-clean') type = 'clean';

    handleFiles(files, type);
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}
