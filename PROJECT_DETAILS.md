# Make Manager - Project Details & Technical Documentation

This document provides an in-depth look at the internal workings, architecture, and API specifications of the **Make Manager** application.

## 1. System Architecture

Make Manager follows a **Client-Server Architecture**:

*   **Frontend (Client):** 
    *   Built with **HTML5, CSS3, JavaScript**.
    *   Single Page Application (SPA) feel using tabbed navigation.
    *   Communicates with backend via **REST API** (`fetch` calls).
    *   Handles file selection, drag-and-drop events, and distinct UI states for converting, merging, etc.
    *   **Glassmorphism UI**: Uses background-blur and semi-transparent layers for a modern aesthetic.

*   **Backend (Server):**
    *   Built with **Python Flask**.
    *   Stateless REST API endpoints (except for History tracking).
    *   **File Processing**: Uses libraries like `pypdf`, `pdf2image`, `Pillow` to manipulate files on disk.
    *   **Storage**: 
        *   `uploads/`: Temporary storage for incoming files.
        *   `outputs/`: Storage for processed files ready for download.
        *   `history.json`: JSON-based persistent storage for operation logs.

## 2. API Reference

### Base URL
`http://127.0.0.1:5000/api`

### Endpoints

#### `GET /api/stats`
*   **Description**: Returns current usage statistics.
*   **Response**:
    ```json
    {
      "current_uploads": 5,
      "total_processed": 12
    }
    ```

#### `POST /api/convert/<target_format>`
*   **Description**: Converts uploaded file(s) to the specified format.
*   **Parameters**:
    *   `target_format` (URL Path): `pdf`, `docx`, `png`, `zip`, etc.
    *   `files` (Form Data): List of files to convert.
*   **Behavior**:
    *   Single File -> Returns the converted file directly.
    *   Multiple Files -> Converts all and returns a **ZIP** archive.

#### `POST /api/merge`
*   **Description**: Merges multiple files into a single PDF.
*   **Parameters**:
    *   `files` (Form Data): List of PDF or Image files.
*   **Behavior**: 
    *   Auto-converts images (PNG/JPG) to temporary PDFs.
    *   Merges all inputs sequentially.
    *   Returns one `merged_timestamp.pdf`.

#### `POST /api/clean`
*   **Description**: Attempts to remove watermarks/overlays from a PDF or Image.
*   **Parameters**:
    *   `file` (Form Data): Single file.
*   **Behavior**: Re-writes PDF structure to strip unanchored layers (Basic implementation).

#### `GET /api/history`
*   **Description**: Retreives the log of past operations.
*   **Response**: Array of history objects.
    ```json
    [
      {
        "id": "20260120...",
        "filename": "result.pdf",
        "action": "Merge",
        "timestamp": "2026-01-20 12:00:00"
      }
    ]
    ```

#### `GET /api/restore/<filename>`
*   **Description**: Downloads a previously processed file.
*   **Parameters**: `filename` (URL Path).

## 3. Directory Structure

```
Make Manager/
├── backend/
│   ├── app.py              # Main Flask Entrypoint
│   ├── requirements.txt    # Python Dependencies
│   ├── history.json        # Data Store
│   ├── uploads/            # Temp Uploads
│   ├── outputs/            # Processed Results
│   └── utils/
│       └── file_ops.py     # Core Logic (Convert, Merge, Clean, Log)
├── frontend/
│   ├── index.html          # Main UI
│   ├── css/
│   │   └── style.css       # Styling
│   └── js/
│       └── script.js       # Frontend Logic & API Integation
└── README.md               # Quick Start Guide
```

## 4. Key Algorithms

### Batch Conversion
1.  Receives list of files.
2.  Iterates and calls `convert_file` for each.
3.  Collects output paths.
4.  Creates a dynamic `ZipFile` object.
5.  Writes all outputs into the Zip.
6.  Serve the Zip to user.

### Hybrid Merge
1.  Iterates through input file list.
2.  **Check**: Is it a PDF?
    *   Yes: Append to `PdfMerger`.
    *   No (Image): Use `Pillow` to convert to a temp PDF -> Append to `PdfMerger`.
3.  Write final stream to disk.
4.  Cleanup temporary PDF chunks.

## 5. Future Roadmap
*   **Cloud Storage**: Move `uploads`/`outputs` to AWS S3 / Google Cloud Storage.
*   **Auth**: Add User Accounts to have private history.
*   **Advanced OCR**: Use Tesseract for scanning text from images.
*   **Frontend Framework**: Migrate to React/Vue for better state management at scale.
