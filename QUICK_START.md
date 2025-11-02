# 🚀 Quick Start Guide - AI-Powered PDF to HTML Converter

## What You Have Now

✅ **PDF to HTML Converter** (`app.py`)
- Converts PDFs to semantic HTML
- Extracts images and positions them correctly
- Applies professional CSS styling
- Generates clean, readable HTML

✅ **AI-Powered Improver** (`ai_html_improver.py`) - **NEW!**
- Uses OpenAI GPT-4 Vision to compare PDF vs HTML
- Provides specific CSS improvements
- Automatically applies fixes
- Generates detailed analysis reports

## 🎯 Complete Workflow

### Step 1: Convert PDF to HTML

```bash
source .venv/bin/activate
python3 app.py
```

**Output:**
- `CU-RO-Membrane-Cartridge-Change-out_iom.html` (styled HTML)
- `images/` directory with extracted images

### Step 2: Test Your Setup (Optional but Recommended)

```bash
python3 test_ai_setup.py
```

This will verify:
- ✓ OpenAI API key is loaded
- ✓ All dependencies are installed
- ✓ Required files exist
- ✓ API connection works (optional test)

### Step 3: Run AI Analysis

```bash
python3 ai_html_improver.py
```

**What happens:**
1. Converts PDF pages to images (4 pages max)
2. Sends to OpenAI GPT-4 Vision
3. AI analyzes layout, typography, images, spacing, etc.
4. Returns detailed improvement suggestions
5. Saves to `ai_analysis.json`
6. Asks if you want to apply CSS improvements

**Output:**
- `ai_analysis.json` - Detailed analysis with specific fixes
- `*_improved.html` - HTML with AI-recommended CSS (if you choose to apply)

### Step 4: Review & Iterate

1. Open `ai_analysis.json` to see detailed recommendations
2. Compare original HTML with `*_improved.html`
3. If needed, make manual adjustments
4. Re-run AI analysis to verify improvements

## 📊 What the AI Analyzes

The AI performs a comprehensive comparison:

### Layout & Structure ✓
- Page width, margins, padding
- Element positioning
- Content flow and spacing
- White space usage

### Typography ✓
- Font sizes, weights, families
- Text alignment
- Line heights
- Heading hierarchy

### Images ✓
- Position relative to text
- Sizes and aspect ratios
- Captions and styling
- Borders and shadows

### Tables ✓
- Border styles
- Cell spacing and padding
- Header styling
- Column widths

### Colors ✓
- Text and background colors
- Borders
- Highlights
- Overall color scheme

## 💡 Example AI Output

```json
{
  "overall_assessment": "7/10 - Good structure but spacing needs work",
  "critical_issues": [
    "Images are too large and not properly aligned",
    "Heading font sizes don't match PDF hierarchy",
    "Table borders are missing"
  ],
  "layout_improvements": [
    {
      "issue": "Images are full-width but should be smaller",
      "css_fix": "figure.center img { max-width: 60%; margin: 0 auto; }"
    }
  ],
  "priority_actions": [
    "1. Reduce image sizes to 60% width",
    "2. Adjust h1 font size to 20pt",
    "3. Add table borders"
  ]
}
```

## 🔧 Configuration

### Analyze More Pages

Edit `ai_html_improver.py`, line ~43:

```python
self.convert_pdf_pages_to_images(max_pages=4)  # Change to 6, 8, etc.
```

**Note:** More pages = higher API cost

### Use Different AI Model

Edit `ai_html_improver.py`, line ~293:

```python
improver.analyze_with_openai(model="gpt-4o")  # or "gpt-4-turbo"
```

**Models:**
- `gpt-4o` - Best quality, most expensive (~$0.10-0.30 per analysis)
- `gpt-4-turbo` - Good quality, cheaper (~$0.05-0.15 per analysis)
- `gpt-4o-mini` - Fastest, cheapest (~$0.01-0.03 per analysis)

## 💰 Cost Estimate

**Per Analysis (4 pages, GPT-4o):**
- Input tokens: ~8,000-12,000 (images + HTML)
- Output tokens: ~2,000-4,000 (analysis)
- **Total: ~$0.10-0.30**

**Tips to reduce costs:**
- Use `gpt-4o-mini` for testing
- Reduce number of pages analyzed
- Only run when needed (not for every small change)

## ⚙️ Environment Setup

Your `.env` file should contain:

```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxx
```

**Security Tips:**
- Never commit `.env` to git
- Keep your API key secret
- Set spending limits in OpenAI dashboard

## 🐛 Troubleshooting

### "OPENAI_API_KEY not found"

```bash
# Check .env file exists
ls -la .env

# Verify it has the key
cat .env | grep OPENAI_API_KEY
```

### "Rate limit exceeded"

- You're making too many requests
- Wait 60 seconds and try again
- Check your OpenAI usage limits

### "Model not found" or "Insufficient quota"

- Your API key doesn't have GPT-4 access
- Upgrade your OpenAI plan
- Or use `gpt-4o-mini` instead

### Images not appearing in analysis

- Check PDF has actual content
- Try increasing DPI in `convert_pdf_pages_to_images()`
- Verify images folder exists

### JSON parsing error

- AI returned text instead of JSON
- Check `ai_analysis.txt` for raw output
- Try running again (GPT can vary)

## 📁 Project Structure

```
pdf_to_html_parts_town/
├── app.py                          # Main PDF to HTML converter
├── ai_html_improver.py            # AI comparison & improvement tool ⭐ NEW
├── test_ai_setup.py               # Setup verification script ⭐ NEW
├── styles.css                      # CSS template
├── requirements.txt                # Python dependencies
├── .env                           # OpenAI API key (keep secret!)
├── README.md                      # Main documentation
├── AI_IMPROVER_README.md         # Detailed AI tool docs ⭐ NEW
├── QUICK_START.md                # This file ⭐ NEW
├── CU-RO-Membrane-Cartridge-Change-out_iom.pdf
├── CU-RO-Membrane-Cartridge-Change-out_iom.html
└── images/                        # Extracted images
    ├── page2_img1.jpeg
    └── ...
```

## 🎓 Learning Resources

- **OpenAI API Docs**: https://platform.openai.com/docs
- **GPT-4 Vision Guide**: https://platform.openai.com/docs/guides/vision
- **API Pricing**: https://openai.com/api/pricing/

## 🚨 Important Notes

1. **API Costs**: Every analysis costs money. Use wisely!
2. **Quality**: GPT-4o gives best results but costs more
3. **Iterations**: May need 2-3 runs for perfect results
4. **Manual Touch**: Some things may need manual adjustment
5. **Review First**: Always review AI suggestions before applying

## ✅ Success Checklist

Before running AI analysis:

- [ ] `.env` file exists with valid API key
- [ ] `openai` and `python-dotenv` installed
- [ ] PDF and HTML files exist
- [ ] Ran `test_ai_setup.py` successfully
- [ ] Understand API will cost money (~$0.10-0.30)

## 🎉 Ready to Go!

You're all set! Run:

```bash
python3 ai_html_improver.py
```

And watch the AI make your HTML look exactly like your PDF! 🚀

---

**Questions?** Check `AI_IMPROVER_README.md` for detailed documentation.

