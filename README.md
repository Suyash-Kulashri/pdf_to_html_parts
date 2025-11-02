# PDF to HTML Converter with CSS Styling

This project converts PDF documents to semantically structured HTML with professional CSS styling.

## Features

✅ **Semantic HTML Structure**
- Automatically detects and converts headings (H1, H2, H3, H4) based on font size and styling
- Converts text to properly formatted paragraphs
- Extracts and positions images in the correct document flow
- Extracts tables with proper HTML table structure

✅ **Professional CSS Styling**
- Inline CSS embedded directly in the HTML file
- Universal styling for technical documents
- Responsive design for mobile and desktop viewing
- Print-optimized styles
- Clean, professional appearance matching PDF layout

✅ **Image Handling**
- Images are extracted and saved to an `images/` directory
- Images are positioned in the HTML based on their location in the PDF
- Proper `<figure>` and `<figcaption>` tags for accessibility
- Images are styled with borders and centered alignment

✅ **Table Support**
- Automatic table detection and extraction
- Proper table structure with `<thead>`, `<tbody>`, `<tr>`, `<th>`, and `<td>` tags
- Styled tables with alternating row colors
- Border styling for better readability

## Files

- `app.py` - Main conversion script
- `styles.css` - External CSS file (loaded inline into HTML)
- `requirements.txt` - Python dependencies

## Usage

### Basic Usage

```python
from app import PDFToSemanticHTML

# Convert a PDF to HTML
converter = PDFToSemanticHTML("your_document.pdf")
converter.save_html()
```

### Advanced Usage

```python
# Specify output path
converter = PDFToSemanticHTML(
    pdf_path="input.pdf",
    output_path="output.html"
)

# Control what gets extracted
converter.save_html(
    include_images=True,   # Include images
    include_tables=True    # Include tables
)
```

### Running from Command Line

```bash
# Activate virtual environment
source .venv/bin/activate

# Run the converter
python3 app.py
```

## CSS Styling

The CSS file (`styles.css`) provides styling for:

### Headings
- H1: 18pt, bold (main titles)
- H2: 14pt, bold (section headers)
- H3: 12pt, bold (subsections)
- H4: 11pt, bold (minor headings)

### Paragraphs
- 11pt font size
- Justified text alignment
- Proper line spacing (1.5)

### Tables
- Full width with borders
- Header row with gray background
- Alternating row colors for readability
- Hover effects

### Images
- Centered by default
- Maximum width 100% (responsive)
- Border and padding for visual separation
- Figure captions in italics

### Layout
- Page width: 8.5 inches (standard letter size)
- Proper margins and padding
- Print-friendly styles
- Responsive for mobile devices

## How It Works

1. **Text Extraction**: Uses PyMuPDF (fitz) to extract text with font information
2. **Structure Detection**: Analyzes font sizes and styles to determine headings vs paragraphs
3. **Image Extraction**: Extracts images and determines their position in the document
4. **Table Extraction**: Uses Camelot to detect and extract tables
5. **Content Ordering**: Sorts all content (text, images, tables) by vertical position on each page
6. **HTML Generation**: Creates semantic HTML with inline CSS styling

## Dependencies

- `PyMuPDF` (fitz) - PDF text and image extraction
- `pdfplumber` - Additional PDF processing
- `camelot-py` - Table extraction
- `pypdf` - PDF reading utilities
- `cryptography` - For encrypted PDFs

## Output Structure

```
your_document.html          # Main HTML file with inline CSS
images/                     # Directory containing extracted images
  ├── page1_img1.jpeg
  ├── page2_img1.jpeg
  └── ...
```

## Customization

### Modifying CSS Styles

Edit `styles.css` to customize the appearance. The CSS is automatically loaded inline into the HTML output.

### Adjusting Heading Detection

Modify the `_categorize_text()` method in `app.py` to adjust font size thresholds for heading detection.

### Image Positioning

The script attempts to detect the exact position of images in the PDF. If position cannot be determined, images are distributed evenly on the page.

## Best Practices

1. **For Technical Documents**: The default styling works well for instruction manuals, technical documents, and reports
2. **For All PDF Types**: The CSS is designed to be universal and work with various document types
3. **Accessibility**: Images include alt text and captions for screen readers
4. **Responsive**: The HTML works well on both desktop and mobile devices

## Troubleshooting

- **Images not appearing**: Check that the `images/` directory exists and images were extracted
- **Incorrect heading levels**: Adjust font size thresholds in `_categorize_text()`
- **Tables not extracting**: Try installing `ghostscript` which Camelot depends on
- **Encrypted PDFs**: Ensure `cryptography` package is installed

## License

This project is open source and available for use in your projects.

