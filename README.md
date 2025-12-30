# Lovable to WordPress Theme Converter

একটি Streamlit-based tool যা Lovable দিয়ে তৈরি website এর zip file কে WordPress theme এ convert করে।

## Features

- ✅ Lovable website zip file upload
- ✅ Automatic WordPress theme structure generation
- ✅ Asset files (CSS, JS, images) preservation
- ✅ WordPress theme files creation (style.css, functions.php, index.php, header.php, footer.php)
- ✅ Ready-to-use WordPress theme zip download

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the Streamlit app:
```bash
streamlit run app.py
```

2. Open your browser and go to the URL shown (usually `http://localhost:8501`)

3. Upload your Lovable website zip file

4. Wait for conversion to complete

5. Download the generated WordPress theme zip file

6. Install the theme in WordPress:
   - Go to WordPress Admin → Appearance → Themes
   - Click "Add New" → "Upload Theme"
   - Upload the downloaded zip file
   - Activate the theme

## WordPress Theme Structure

The converter creates a standard WordPress theme with:

- `style.css` - Theme stylesheet with WordPress theme header
- `functions.php` - Theme functions and setup
- `index.php` - Main template file
- `header.php` - Header template
- `footer.php` - Footer template
- `assets/` - All CSS, JS, images, and other assets from your Lovable website

## Notes

- The converter automatically detects theme name from package.json or uses directory name
- All asset paths are updated to work with WordPress theme structure
- Original HTML structure is preserved in header and footer templates
- You may need to customize the theme further after installation

## Requirements

- Python 3.7+
- Streamlit
- WordPress 5.0+ (for the generated theme)

## License

MIT License

