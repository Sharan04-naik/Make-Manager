# Make Manager

Make Manager is a comprehensive web-based file management and manipulation tool. It allows users to convert, merge, scan, and clean documents seamlessly through a modern, glassmorphism-styled dashboard.

## 🚀 Features

### 1. **Convert**
*   **Formats Supported:** Convert files from/to PDF, Word (DOCX), PowerPoint (PPT), Zip, and Images (PNG/JPG).
*   **Batch Conversion:** Upload multiple files at once and convert them in a single batch. Example: 3 PNGs → 1 Zip file containing converted PDFs.

### 2. **Merge**
*   **Combine Files:** Merge multiple PDF files into a single document.
*   **Hybrid Merge:** Drag and drop **Images** (PNG/JPG) along with PDFs. Images are automatically converted and merged!
*   **Reorder/Remove:** flexible selection list to manage files before merging.

### 3. **Scan (Simulated)**
*   **Image to PDF:** Simulate scanning by uploading multiple images from your camera or drive and stitching them into a single PDF document.

### 4. **Cleaner (Watermark Remover)**
*   **Enhance Documents:** Remove basic watermark overlays or clean up PDF structures.
*   **Image/PDF Support:** Works on both standard documents and images.

### 5. **History & Restore**
*   **Track Activity:** All successful operations are logged in the History tab.
*   **Restore:** Accidentally closed the download? Go to History and re-download your files instantly.

## 🛠️ Tech Stack

*   **Frontend:** HTML5, CSS3 (Glassmorphism UI), JavaScript (Vanilla)
*   **Backend:** Python (Flask)
*   **Libraries:** `pypdf`, `pdf2image`, `Pillow`, `pdf2docx`, `flask-cors`

## 📦 Installation

1.  **Clone the repository**
    ```bash
    git clone https://github.com/your-username/make-manager.git
    cd make-manager
    ```

2.  **Setup Backend**
    ```bash
    cd backend
    pip install -r requirements.txt
    python app.py
    ```
    *Server will start at `http://127.0.0.1:5000`*

3.  **Run Frontend**
    *   Open `frontend/index.html` in your browser.

## 📝 Usage

*   **Dashboard:** View your current upload stats.
*   **Drag & Drop:** All tools support drag-and-drop file inputs.
*   **Notifications:** Real-time activity log on the dashboard.

---
*Built with ❤️ by Make Manager Team*
