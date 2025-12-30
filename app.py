import streamlit as st  # type: ignore
import zipfile
import os
import tempfile
import shutil
from pathlib import Path
from converter import convert_to_wordpress_theme

def get_directory_tree(directory, prefix="", max_depth=3, current_depth=0):
    """Generate a tree structure of the directory"""
    if current_depth >= max_depth:
        return ""
    
    tree = ""
    items = sorted(Path(directory).iterdir(), key=lambda x: (x.is_file(), x.name))
    
    for i, item in enumerate(items):
        is_last = i == len(items) - 1
        current_prefix = "└── " if is_last else "├── "
        tree += f"{prefix}{current_prefix}{item.name}\n"
        
        if item.is_dir() and current_depth < max_depth - 1:
            extension = "    " if is_last else "│   "
            tree += get_directory_tree(
                item, 
                prefix + extension, 
                max_depth, 
                current_depth + 1
            )
    
    return tree

st.set_page_config(
    page_title="Lovable to WordPress Theme Converter",
    page_icon="🔄",
    layout="wide"
)

st.title("🔄 Lovable to WordPress Theme Converter")
st.markdown("""
This tool converts your Lovable-made website into a WordPress theme.
Upload your website's zip file and get a ready-to-use WordPress theme!
""")

# File upload
uploaded_file = st.file_uploader(
    "Upload your Lovable website ZIP file",
    type=['zip'],
    help="Upload the zip file containing your Lovable website"
)

if uploaded_file is not None:
    # Create temporary directories
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        input_zip_path = temp_path / "input.zip"
        extract_path = temp_path / "extracted"
        output_path = temp_path / "wordpress-theme"
        
        # Save uploaded file
        with open(input_zip_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.success("✅ File uploaded successfully!")
        
        # Extract the zip file
        try:
            with zipfile.ZipFile(input_zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_path)
            st.info("📦 Extracting files...")
            
            # Find the main website directory
            extracted_items = list(extract_path.iterdir())
            if len(extracted_items) == 1 and extracted_items[0].is_dir():
                website_path = extracted_items[0]
            else:
                website_path = extract_path
            
            # Convert to WordPress theme
            with st.spinner("🔄 Converting to WordPress theme..."):
                theme_name = convert_to_wordpress_theme(website_path, output_path)
            
            st.success(f"✅ Conversion complete! Theme name: **{theme_name}**")
            
            # Create output zip
            output_zip_path = temp_path / f"{theme_name}.zip"
            with zipfile.ZipFile(output_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(output_path):
                    for file in files:
                        file_path = Path(root) / file
                        arcname = file_path.relative_to(output_path)
                        zipf.write(file_path, arcname)
            
            # Download button
            with open(output_zip_path, 'rb') as f:
                st.download_button(
                    label="📥 Download WordPress Theme ZIP",
                    data=f.read(),
                    file_name=f"{theme_name}.zip",
                    mime="application/zip"
                )
            
            # Show theme structure
            with st.expander("📁 Theme Structure"):
                st.code(get_directory_tree(output_path), language="text")
                
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.exception(e)

