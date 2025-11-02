import fitz  # PyMuPDF
import pdfplumber
import camelot
import re
from pathlib import Path
import os


class PDFToSemanticHTML:
    def __init__(self, pdf_path, output_path=None):
        """
        Initialize PDF to HTML converter
        
        Args:
            pdf_path: Path to the PDF file
            output_path: Path for output HTML file (optional)
        """
        self.pdf_path = pdf_path
        self.pdf_name = Path(pdf_path).stem
        self.output_path = output_path or f"{self.pdf_name}.html"
        self.html_content = []
        self.page_content = {}  # Store content per page including images
        
    def extract_text_with_structure(self):
        """Extract text from PDF with structural information"""
        doc = fitz.open(self.pdf_path)
        
        for page_num, page in enumerate(doc):
            if page_num not in self.page_content:
                self.page_content[page_num] = []
            
            blocks = page.get_text("dict")["blocks"]
            
            for block in blocks:
                if block["type"] == 0:  # Text block
                    for line in block["lines"]:
                        text = ""
                        font_size = 0
                        is_bold = False
                        
                        for span in line["spans"]:
                            text += span["text"]
                            font_size = max(font_size, span["size"])
                            # Check if font name contains 'Bold'
                            if "bold" in span["font"].lower():
                                is_bold = True
                        
                        text = text.strip()
                        if text:
                            html_element = self._categorize_text(text, font_size, is_bold)
                            self.page_content[page_num].append({
                                'type': 'text',
                                'content': html_element,
                                'y_position': block.get('bbox', [0, 0, 0, 0])[1]  # y-coordinate
                            })
        
        doc.close()
    
    def _categorize_text(self, text, font_size, is_bold):
        """Categorize text based on font size and styling and return HTML element"""
        # Heading detection based on font size and boldness
        if font_size > 16 or (font_size > 14 and is_bold):
            return f"<h1>{self._escape_html(text)}</h1>"
        elif font_size > 14 or (font_size > 12 and is_bold):
            return f"<h2>{self._escape_html(text)}</h2>"
        elif font_size > 12 or (font_size > 10 and is_bold):
            return f"<h3>{self._escape_html(text)}</h3>"
        elif font_size > 10 and is_bold:
            return f"<h4>{self._escape_html(text)}</h4>"
        else:
            # Regular paragraph text
            return f"<p>{self._escape_html(text)}</p>"
    
    def extract_tables(self):
        """Extract tables from PDF using Camelot"""
        try:
            # Try lattice method first (for bordered tables)
            tables = camelot.read_pdf(self.pdf_path, flavor='lattice', pages='all')
            
            # If no tables found, try stream method (for borderless tables)
            if len(tables) == 0:
                tables = camelot.read_pdf(self.pdf_path, flavor='stream', pages='all')
            
            for idx, table in enumerate(tables):
                self.html_content.append(self._table_to_html(table.df, idx))
                
        except Exception as e:
            print(f"Warning: Could not extract tables: {e}")
    
    def _table_to_html(self, df, table_num):
        """Convert pandas DataFrame to HTML table with proper tr/td tags"""
        html = [f'<table class="table-{table_num}">']
        
        # Add header
        html.append('  <thead>')
        html.append('    <tr>')
        for col in df.columns:
            html.append(f'      <th>{self._escape_html(str(col))}</th>')
        html.append('    </tr>')
        html.append('  </thead>')
        
        # Add body
        html.append('  <tbody>')
        for _, row in df.iterrows():
            html.append('    <tr>')
            for cell in row:
                html.append(f'      <td>{self._escape_html(str(cell))}</td>')
            html.append('    </tr>')
        html.append('  </tbody>')
        html.append('</table>')
        
        return '\n'.join(html)
    
    def extract_images(self, output_dir="images"):
        """Extract images from PDF and integrate them into page content"""
        os.makedirs(output_dir, exist_ok=True)
        doc = fitz.open(self.pdf_path)
        image_list = []
        
        for page_num, page in enumerate(doc):
            if page_num not in self.page_content:
                self.page_content[page_num] = []
            
            images = page.get_images(full=True)
            
            for img_idx, img in enumerate(images):
                try:
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    
                    image_filename = f"page{page_num + 1}_img{img_idx + 1}.{image_ext}"
                    image_path = os.path.join(output_dir, image_filename)
                    
                    with open(image_path, "wb") as img_file:
                        img_file.write(image_bytes)
                    
                    # Get image position on page
                    y_position = None
                    try:
                        # Try to get image position by finding it in the page blocks
                        blocks = page.get_text("dict")["blocks"]
                        for block in blocks:
                            if block.get("type") == 1:  # Image block
                                # Check if this image block matches our xref
                                block_xref = block.get("number")  # Some versions use "number"
                                if block_xref is None:
                                    # Try alternative methods to match the image
                                    block_xref = block.get("xref")
                                if block_xref == xref:
                                    y_position = block["bbox"][1]  # y0 coordinate
                                    break
                        
                        # If still not found, estimate position based on page layout
                        if y_position is None:
                            # Place images evenly distributed on the page based on their index
                            page_height = page.rect.height
                            # Distribute images across the page
                            y_position = (page_height / (len(images) + 1)) * (img_idx + 1)
                    except Exception as e:
                        page_height = 792  # Default US Letter height in points
                        y_position = (page_height / (len(images) + 1)) * (img_idx + 1)
                    
                    # Create HTML for image
                    image_html = (
                        f'<figure class="center">\n'
                        f'  <img src="{image_path}" alt="Figure {img_idx + 1} from page {page_num + 1}">\n'
                        f'  <figcaption>Figure {img_idx + 1}</figcaption>\n'
                        f'</figure>'
                    )
                    
                    self.page_content[page_num].append({
                        'type': 'image',
                        'content': image_html,
                        'y_position': y_position
                    })
                    image_list.append(image_path)
                    
                except Exception as e:
                    print(f"Warning: Could not extract image {img_idx + 1} from page {page_num + 1}: {e}")
        
        doc.close()
        return image_list
    
    def _escape_html(self, text):
        """Escape HTML special characters"""
        if not isinstance(text, str):
            text = str(text)
        return (text.replace("&", "&amp;")
                   .replace("<", "&lt;")
                   .replace(">", "&gt;")
                   .replace('"', "&quot;")
                   .replace("'", "&#39;"))
    
    def _load_css(self):
        """Load CSS content from styles.css file or return default CSS"""
        css_path = Path(__file__).parent / "styles.css"
        try:
            with open(css_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            # Return default inline CSS if file not found
            return """
/* PDF to HTML Styling - Universal CSS for Technical Documents */
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'Arial', 'Helvetica', sans-serif; font-size: 11pt; line-height: 1.6; color: #000; background-color: #fff; max-width: 8.5in; margin: 0 auto; padding: 0.75in; }
h1 { font-size: 18pt; font-weight: bold; color: #000; margin: 0.5em 0 0.3em 0; line-height: 1.3; }
h2 { font-size: 14pt; font-weight: bold; color: #000; margin: 0.4em 0 0.25em 0; line-height: 1.3; }
h3 { font-size: 12pt; font-weight: bold; color: #000; margin: 0.3em 0 0.2em 0; line-height: 1.3; }
h4 { font-size: 11pt; font-weight: bold; color: #000; margin: 0.25em 0 0.15em 0; line-height: 1.3; }
p { font-size: 11pt; margin: 0.15em 0; line-height: 1.5; text-align: justify; }
table { width: 100%; border-collapse: collapse; margin: 1em 0; font-size: 10pt; page-break-inside: avoid; }
thead { background-color: #f0f0f0; }
th { font-weight: bold; text-align: left; padding: 8px 10px; border: 1px solid #333; background-color: #e0e0e0; }
td { padding: 6px 10px; border: 1px solid #666; vertical-align: top; }
tbody tr:nth-child(even) { background-color: #f9f9f9; }
figure { margin: 1em 0; text-align: center; page-break-inside: avoid; clear: both; }
img { max-width: 100%; height: auto; display: block; margin: 0 auto; border: 1px solid #ddd; padding: 5px; background-color: #fff; }
figcaption { font-size: 9pt; font-style: italic; color: #555; margin-top: 0.5em; text-align: center; }
figure.center { margin: 1em auto; text-align: center; }
"""
    
    def generate_html(self, include_images=True, include_tables=True):
        """Generate complete HTML document"""
        # Clear previous content
        self.html_content = []
        self.page_content = {}
        
        # Extract content
        self.extract_text_with_structure()
        
        if include_images:
            self.extract_images()
        
        # Sort and merge content from all pages by position
        for page_num in sorted(self.page_content.keys()):
            # Sort content by y_position to maintain document flow
            sorted_content = sorted(self.page_content[page_num], key=lambda x: x['y_position'])
            for item in sorted_content:
                self.html_content.append(item['content'])
        
        if include_tables:
            self.extract_tables()
        
        # Load CSS
        css_content = self._load_css()
        
        # Add HTML structure with inline CSS
        html_parts = [
            '<!DOCTYPE html>',
            '<html lang="en">',
            '<head>',
            '  <meta charset="UTF-8">',
            '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
            f'  <title>{self.pdf_name}</title>',
            '  <style>',
            css_content,
            '  </style>',
            '</head>',
            '<body>',
        ]
        
        # Combine all content
        html_parts.extend(self.html_content)
        
        # Close HTML
        html_parts.extend([
            '</body>',
            '</html>'
        ])
        
        return '\n'.join(html_parts)
    
    def save_html(self, include_images=True, include_tables=True):
        """Generate and save HTML file"""
        html_content = self.generate_html(include_images, include_tables)
        
        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"HTML file saved to: {self.output_path}")
        return self.output_path


# Example usage
if __name__ == "__main__":
    # Basic usage - Convert PDF to HTML with CSS styling
    converter = PDFToSemanticHTML("CU-RO-Membrane-Cartridge-Change-out_iom.pdf")
    converter.save_html(include_images=True, include_tables=True)
    
    print(f"\n✓ Conversion complete!")
    print(f"  HTML file: {converter.output_path}")
    print(f"  Images saved to: images/")