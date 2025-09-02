# PDF Compressor

A retro-styled web application for compressing PDF files using Ghostscript, built with Flask and Python. The application allows users to upload PDF files, choose from three compression levels (Max Compression, Optimal Quality/Size, Best Quality), and download the compressed file. The interface features a late-80s aesthetic with a dark background and neon green text, reminiscent of CRT displays.

## Features
- Upload PDF files via drag-and-drop or file browser.
- Three compression options:
  - Max Compression: Smallest file size, lowest quality.
  - Optimal Quality/Size: Balanced quality and size.
  - Best Quality: High quality, larger file size.
- Automatic cleanup of temporary files after download.
- Supports large PDFs (up to 100MB).
- Retro-themed UI inspired by the late 1980s.

## Prerequisites
- Operating System: Windows 10 Pro
- Python: 3.9 or higher
- Ghostscript: Installed and added to system PATH (download from Ghostscript Downloads)
- Port: 5757 (must be free)
