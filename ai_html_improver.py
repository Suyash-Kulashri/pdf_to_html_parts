"""
AI-Powered PDF to HTML Comparison and Improvement Tool

This script uses OpenAI's GPT-4 Vision to:
1. Compare the original PDF with the generated HTML
2. Identify layout, styling, and structural differences
3. Suggest improvements to make HTML match the PDF
4. Apply the improvements automatically
"""

import os
import base64
import json
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
import fitz  # PyMuPDF
from io import BytesIO

# Load environment variables
load_dotenv()


class AIHTMLImprover:
    def __init__(self, pdf_path, html_path):
        """
        Initialize the AI HTML Improver
        
        Args:
            pdf_path: Path to the original PDF
            html_path: Path to the generated HTML
        """
        self.pdf_path = pdf_path
        self.html_path = html_path
        self.api_key = os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables. Please check your .env file.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.pdf_images = []
        
    def convert_pdf_pages_to_images(self, max_pages=4):
        """Convert PDF pages to base64 encoded images for GPT-4 Vision"""
        print(f"Converting PDF pages to images (max {max_pages} pages)...")
        doc = fitz.open(self.pdf_path)
        
        for page_num in range(min(len(doc), max_pages)):
            page = doc[page_num]
            # Render page to image at 150 DPI for good quality
            pix = page.get_pixmap(matrix=fitz.Matrix(150/72, 150/72))
            img_bytes = pix.tobytes("png")
            
            # Convert to base64
            base64_image = base64.b64encode(img_bytes).decode('utf-8')
            self.pdf_images.append({
                'page_num': page_num + 1,
                'base64': base64_image
            })
        
        doc.close()
        print(f"Converted {len(self.pdf_images)} pages to images")
        return self.pdf_images
    
    def read_html_content(self):
        """Read the HTML file content"""
        with open(self.html_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def create_robust_system_prompt(self):
        """Create a comprehensive system prompt for PDF-HTML comparison"""
        return """You are an expert web developer and document layout specialist. Your task is to compare a PDF document with its HTML conversion and provide detailed, actionable improvements to make the HTML visually match the PDF as closely as possible.

ANALYSIS FRAMEWORK:

1. LAYOUT ANALYSIS:
   - Compare overall page structure and content flow
   - Identify spacing issues (margins, padding, line spacing)
   - Check element positioning (headers, paragraphs, images, tables)
   - Verify page width and content centering
   - Assess white space usage and document density

2. TYPOGRAPHY & TEXT STYLING:
   - Font families, sizes, and weights
   - Text alignment (left, center, right, justified)
   - Line heights and letter spacing
   - Bold, italic, and other text decorations
   - Heading hierarchy and visual prominence
   - Special text boxes or callouts

3. IMAGE PLACEMENT & SIZING:
   - Image positions relative to text
   - Image sizes and aspect ratios
   - Image captions and labels
   - Image borders, shadows, or styling
   - Inline vs. block-level image placement
   - Multi-column image layouts

4. TABLES & STRUCTURED DATA:
   - Table borders and cell spacing
   - Header row styling
   - Cell alignment and padding
   - Table width and column proportions
   - Alternating row colors or patterns

5. COLOR & VISUAL STYLING:
   - Background colors
   - Text colors
   - Border colors and styles
   - Highlight or emphasis colors
   - Overall color scheme consistency

6. DOCUMENT SECTIONS & ORGANIZATION:
   - Section breaks and dividers
   - Numbered or bulleted lists
   - Indentation levels
   - Content grouping and hierarchy
   - Warning boxes, notices, or special sections

OUTPUT REQUIREMENTS:

Provide your analysis in the following JSON format:

{
  "overall_assessment": "Brief summary of how well the HTML matches the PDF (1-10 scale)",
  "critical_issues": [
    "List of critical mismatches that significantly affect readability"
  ],
  "layout_improvements": [
    {
      "issue": "Description of the layout problem",
      "current_state": "What it looks like in HTML",
      "desired_state": "What it should look like (based on PDF)",
      "css_fix": "Specific CSS code to fix this",
      "html_fix": "Any HTML structural changes needed (if applicable)"
    }
  ],
  "styling_improvements": [
    {
      "element": "Element type (h1, p, img, table, etc.)",
      "issue": "Styling problem",
      "css_fix": "Specific CSS code to add or modify"
    }
  ],
  "image_positioning": [
    {
      "image": "Image identifier (e.g., 'Figure 1', 'page2_img1.jpeg')",
      "issue": "Position or sizing problem",
      "fix": "How to reposition or resize"
    }
  ],
  "recommended_css": "Complete updated CSS that should be used (incorporating all fixes)",
  "html_modifications": "Any structural HTML changes needed",
  "priority_actions": [
    "Ordered list of changes to implement first for maximum impact"
  ]
}

GUIDELINES:
- Be specific and actionable - provide actual CSS code, not just suggestions
- Consider responsive design implications
- Maintain accessibility (alt text, semantic HTML)
- Prioritize visual fidelity to the PDF
- Explain WHY each change improves the match
- Focus on CSS changes first, HTML structural changes only if necessary
- Provide complete CSS selectors, not fragments
- Consider print layout as well as screen display
"""

    def analyze_with_openai(self, model="gpt-4o"):
        """
        Use OpenAI to analyze PDF images and HTML content
        
        Args:
            model: OpenAI model to use (gpt-4o, gpt-4-turbo, etc.)
        """
        print(f"Analyzing with OpenAI model: {model}")
        
        # Convert PDF to images
        self.convert_pdf_pages_to_images()
        
        # Read HTML
        html_content = self.read_html_content()
        
        # Prepare messages for OpenAI
        messages = [
            {
                "role": "system",
                "content": self.create_robust_system_prompt()
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"""I have converted a PDF document to HTML. Please analyze the original PDF pages (shown as images) and compare them with the generated HTML code to provide detailed improvement suggestions.

Here is the HTML content:

```html
{html_content[:15000]}  # Limit to first 15k chars to avoid token limits
```

Please analyze the PDF images below and provide comprehensive improvement suggestions in the JSON format specified."""
                    }
                ]
            }
        ]
        
        # Add PDF page images
        for img_data in self.pdf_images:
            messages[1]["content"].append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{img_data['base64']}",
                    "detail": "high"
                }
            })
        
        # Call OpenAI API
        print("Sending request to OpenAI...")
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=4000,
                temperature=0.3,  # Lower temperature for more consistent analysis
            )
            
            result = response.choices[0].message.content
            print("\n" + "="*80)
            print("AI ANALYSIS COMPLETE")
            print("="*80 + "\n")
            
            return result
            
        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            raise
    
    def save_analysis(self, analysis, output_file="ai_analysis.json"):
        """Save the AI analysis to a file"""
        # Try to parse as JSON first
        try:
            # Extract JSON from markdown code blocks if present
            if "```json" in analysis:
                json_start = analysis.find("```json") + 7
                json_end = analysis.find("```", json_start)
                analysis = analysis[json_start:json_end].strip()
            elif "```" in analysis:
                json_start = analysis.find("```") + 3
                json_end = analysis.find("```", json_start)
                analysis = analysis[json_start:json_end].strip()
            
            analysis_json = json.loads(analysis)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(analysis_json, f, indent=2, ensure_ascii=False)
            
            print(f"\n✓ Analysis saved to: {output_file}")
            return analysis_json
            
        except json.JSONDecodeError:
            # If not valid JSON, save as text
            output_file = output_file.replace('.json', '.txt')
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(analysis)
            print(f"\n✓ Analysis saved to: {output_file}")
            return None
    
    def apply_css_improvements(self, analysis_json):
        """Apply CSS improvements to the HTML file"""
        if not analysis_json or 'recommended_css' not in analysis_json:
            print("No recommended CSS found in analysis")
            return
        
        print("\nApplying CSS improvements...")
        
        # Read current HTML
        html_content = self.read_html_content()
        
        # Find the <style> section and replace it
        style_start = html_content.find("<style>")
        style_end = html_content.find("</style>") + 8
        
        if style_start != -1 and style_end > style_start:
            new_css = analysis_json['recommended_css']
            new_html = (
                html_content[:style_start] +
                f"<style>\n{new_css}\n</style>" +
                html_content[style_end:]
            )
            
            # Save improved HTML
            improved_path = self.html_path.replace('.html', '_improved.html')
            with open(improved_path, 'w', encoding='utf-8') as f:
                f.write(new_html)
            
            print(f"✓ Improved HTML saved to: {improved_path}")
        else:
            print("Could not find <style> section in HTML")
    
    def print_summary(self, analysis_json):
        """Print a summary of the analysis"""
        if not analysis_json:
            return
        
        print("\n" + "="*80)
        print("ANALYSIS SUMMARY")
        print("="*80)
        
        if 'overall_assessment' in analysis_json:
            print(f"\n📊 Overall Assessment:\n{analysis_json['overall_assessment']}")
        
        if 'critical_issues' in analysis_json:
            print(f"\n⚠️  Critical Issues ({len(analysis_json['critical_issues'])}):")
            for issue in analysis_json['critical_issues']:
                print(f"  • {issue}")
        
        if 'priority_actions' in analysis_json:
            print(f"\n🎯 Priority Actions:")
            for i, action in enumerate(analysis_json['priority_actions'], 1):
                print(f"  {i}. {action}")
        
        print("\n" + "="*80)


def main():
    """Main execution function"""
    print("="*80)
    print("AI-POWERED PDF TO HTML IMPROVEMENT TOOL")
    print("="*80 + "\n")
    
    # Configuration
    pdf_path = "CU-RO-Membrane-Cartridge-Change-out_iom.pdf"
    html_path = "CU-RO-Membrane-Cartridge-Change-out_iom.html"
    
    # Check if files exist
    if not os.path.exists(pdf_path):
        print(f"❌ Error: PDF file not found: {pdf_path}")
        return
    
    if not os.path.exists(html_path):
        print(f"❌ Error: HTML file not found: {html_path}")
        return
    
    # Initialize improver
    try:
        improver = AIHTMLImprover(pdf_path, html_path)
    except ValueError as e:
        print(f"❌ Error: {e}")
        print("\nPlease create a .env file with your OpenAI API key:")
        print("OPENAI_API_KEY=your_api_key_here")
        return
    
    # Run analysis
    try:
        analysis = improver.analyze_with_openai(model="gpt-4o")
        
        print("\n" + analysis)
        
        # Save analysis
        analysis_json = improver.save_analysis(analysis, "ai_analysis.json")
        
        # Print summary
        if analysis_json:
            improver.print_summary(analysis_json)
            
            # Ask if user wants to apply improvements
            apply = input("\n🤔 Would you like to apply the CSS improvements? (yes/no): ").lower().strip()
            if apply in ['yes', 'y']:
                improver.apply_css_improvements(analysis_json)
                print("\n✅ CSS improvements applied!")
            else:
                print("\n📝 You can manually apply the improvements from ai_analysis.json")
        
        print("\n✅ Analysis complete!")
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

