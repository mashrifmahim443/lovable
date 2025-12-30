import os
import shutil
from pathlib import Path
import re

def convert_to_wordpress_theme(website_path, output_path):
    """
    Convert a Lovable website to WordPress theme structure
    
    Args:
        website_path: Path to extracted Lovable website
        output_path: Path where WordPress theme will be created
    
    Returns:
        Theme name (slug)
    """
    website_path = Path(website_path)
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Detect theme name from package.json or directory name
    theme_name = detect_theme_name(website_path)
    theme_slug = slugify(theme_name)
    
    # Copy assets (CSS, JS, images, fonts, etc.)
    copy_assets(website_path, output_path)
    
    # Find and process HTML files
    html_files = find_html_files(website_path)
    
    # Create WordPress theme files
    create_style_css(output_path, theme_name, theme_slug)
    create_functions_php(output_path, theme_slug)
    create_index_php(output_path, html_files, website_path)
    create_header_php(output_path, html_files, website_path)
    create_footer_php(output_path, html_files, website_path)
    
    # Create screenshot.png placeholder if doesn't exist
    if not (output_path / "screenshot.png").exists():
        create_screenshot_placeholder(output_path)
    
    return theme_slug

def detect_theme_name(website_path):
    """Detect theme name from package.json or directory name"""
    package_json = website_path / "package.json"
    if package_json.exists():
        try:
            import json
            with open(package_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
                name = data.get('name', '')
                if name:
                    return name.replace('@', '').replace('/', '-')
        except:
            pass
    
    return website_path.name or "Lovable Theme"

def slugify(text):
    """Convert text to WordPress theme slug format"""
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')

def copy_assets(website_path, output_path):
    """Copy CSS, JS, images, fonts, and other assets"""
    asset_dirs = ['css', 'js', 'images', 'img', 'assets', 'fonts', 'static']
    asset_extensions = ['.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.svg', 
                       '.woff', '.woff2', '.ttf', '.eot', '.ico', '.webp']
    
    # Create assets directory
    assets_dir = output_path / "assets"
    assets_dir.mkdir(exist_ok=True)
    
    # Copy asset directories
    for asset_dir_name in asset_dirs:
        src_dir = website_path / asset_dir_name
        if src_dir.exists() and src_dir.is_dir():
            dst_dir = assets_dir / asset_dir_name
            if dst_dir.exists():
                shutil.rmtree(dst_dir)
            shutil.copytree(src_dir, dst_dir)
    
    # Copy individual asset files from root
    for file in website_path.iterdir():
        if file.is_file() and file.suffix.lower() in asset_extensions:
            shutil.copy2(file, assets_dir / file.name)
    
    # Copy files from dist or build directories
    for build_dir_name in ['dist', 'build', 'public']:
        build_dir = website_path / build_dir_name
        if build_dir.exists() and build_dir.is_dir():
            for item in build_dir.rglob('*'):
                if item.is_file():
                    rel_path = item.relative_to(build_dir)
                    # Skip HTML files
                    if item.suffix.lower() not in ['.html', '.htm']:
                        dst_path = assets_dir / rel_path
                        dst_path.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(item, dst_path)

def find_html_files(website_path):
    """Find all HTML files in the website"""
    html_files = []
    for html_file in website_path.rglob('*.html'):
        html_files.append(html_file)
    return html_files

def extract_head_content(html_files, website_path):
    """Extract head content from HTML files"""
    head_content = []
    for html_file in html_files[:1]:  # Use first HTML file
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # Extract head section
                head_match = re.search(r'<head[^>]*>(.*?)</head>', content, re.DOTALL | re.IGNORECASE)
                if head_match:
                    head_content.append(head_match.group(1))
        except:
            pass
    return '\n'.join(head_content)

def extract_body_content(html_files, website_path):
    """Extract body content from HTML files"""
    body_content = []
    for html_file in html_files[:1]:  # Use first HTML file
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # Extract body section
                body_match = re.search(r'<body[^>]*>(.*?)</body>', content, re.DOTALL | re.IGNORECASE)
                if body_match:
                    body_content.append(body_match.group(1))
        except:
            pass
    return '\n'.join(body_content)

def fix_asset_paths(content, website_path):
    """Fix asset paths to work with WordPress theme structure"""
    # Replace common asset paths
    patterns = [
        (r'src=["\']([^"\']*\.(js|png|jpg|jpeg|gif|svg|webp))["\']', r'src="<?php echo get_template_directory_uri(); ?>/assets/\1"'),
        (r'href=["\']([^"\']*\.css)["\']', r'href="<?php echo get_template_directory_uri(); ?>/assets/\1"'),
        (r'url\(["\']?([^"\')]*\.(png|jpg|jpeg|gif|svg|woff|woff2|ttf))["\']?\)', r'url(<?php echo get_template_directory_uri(); ?>/assets/\1)'),
    ]
    
    for pattern, replacement in patterns:
        content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)
    
    return content

def create_style_css(output_path, theme_name, theme_slug):
    """Create style.css with WordPress theme header"""
    style_css = f"""/*
Theme Name: {theme_name}
Theme URI: https://wordpress.org/themes/{theme_slug}/
Author: Converted from Lovable
Author URI: https://lovable.dev
Description: WordPress theme converted from Lovable website
Version: 1.0.0
Requires at least: 5.0
Tested up to: 6.4
Requires PHP: 7.4
License: GNU General Public License v2 or later
License URI: http://www.gnu.org/licenses/gpl-2.0.html
Text Domain: {theme_slug}
Tags: custom, lovable, converted
*/

/* WordPress Theme Styles */
"""
    
    # Try to find and include original CSS files
    assets_dir = output_path / "assets"
    css_files = []
    if assets_dir.exists():
        for css_file in assets_dir.rglob('*.css'):
            css_files.append(css_file)
    
    if css_files:
        style_css += "\n/* Imported CSS files */\n"
        for css_file in css_files[:5]:  # Limit to first 5 CSS files
            rel_path = css_file.relative_to(assets_dir)
            style_css += f"@import url('assets/{rel_path}');\n"
    
    with open(output_path / "style.css", 'w', encoding='utf-8') as f:
        f.write(style_css)

def create_functions_php(output_path, theme_slug):
    """Create functions.php with WordPress theme setup"""
    functions_php = f"""<?php
/**
 * {theme_slug} Theme Functions
 * Converted from Lovable website
 */

if (!defined('ABSPATH')) {{
    exit; // Exit if accessed directly
}}

/**
 * Theme setup
 */
function {theme_slug}_setup() {{
    // Add theme support
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('html5', array(
        'search-form',
        'comment-form',
        'comment-list',
        'gallery',
        'caption',
    ));
    
    // Register navigation menus
    register_nav_menus(array(
        'primary' => __('Primary Menu', '{theme_slug}'),
    ));
}}
add_action('after_setup_theme', '{theme_slug}_setup');

/**
 * Enqueue scripts and styles
 */
function {theme_slug}_scripts() {{
    // Theme stylesheet
    wp_enqueue_style('{theme_slug}-style', get_stylesheet_uri(), array(), '1.0.0');
    
    // Enqueue additional CSS files from assets
    $css_files = glob(get_template_directory() . '/assets/**/*.css');
    foreach ($css_files as $index => $css_file) {{
        $handle = '{theme_slug}-css-' . $index;
        $uri = str_replace(get_template_directory(), get_template_directory_uri(), $css_file);
        wp_enqueue_style($handle, $uri, array(), '1.0.0');
    }}
    
    // Enqueue JavaScript files from assets
    $js_files = glob(get_template_directory() . '/assets/**/*.js');
    foreach ($js_files as $index => $js_file) {{
        $handle = '{theme_slug}-js-' . $index;
        $uri = str_replace(get_template_directory(), get_template_directory_uri(), $js_file);
        wp_enqueue_script($handle, $uri, array(), '1.0.0', true);
    }}
}}
add_action('wp_enqueue_scripts', '{theme_slug}_scripts');
"""
    
    with open(output_path / "functions.php", 'w', encoding='utf-8') as f:
        f.write(functions_php)

def create_index_php(output_path, html_files, website_path):
    """Create index.php - main WordPress template"""
    index_php = """<?php
/**
 * The main template file
 */
get_header();
?>

<main id="main" class="site-main">
    <?php
    if (have_posts()) {
        while (have_posts()) {
            the_post();
            ?>
            <article id="post-<?php the_ID(); ?>" <?php post_class(); ?>>
                <header class="entry-header">
                    <?php the_title('<h1 class="entry-title">', '</h1>'); ?>
                </header>
                
                <div class="entry-content">
                    <?php the_content(); ?>
                </div>
            </article>
            <?php
        }
    } else {
        ?>
        <p><?php esc_html_e('No content found.', 'textdomain'); ?></p>
        <?php
    }
    ?>
</main>

<?php
get_footer();
"""
    
    with open(output_path / "index.php", 'w', encoding='utf-8') as f:
        f.write(index_php)

def create_header_php(output_path, html_files, website_path):
    """Create header.php from HTML files"""
    head_content = extract_head_content(html_files, website_path)
    body_start = extract_body_start(html_files, website_path)
    
    header_php = """<!DOCTYPE html>
<html <?php language_attributes(); ?>>
<head>
    <meta charset="<?php bloginfo('charset'); ?>">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <?php wp_head(); ?>
"""
    
    if head_content:
        # Clean and add head content (meta tags, etc.)
        header_php += "    <!-- Original head content -->\n"
        # Remove duplicate meta tags and scripts that WordPress handles
        cleaned_head = clean_head_content(head_content)
        header_php += cleaned_head + "\n"
    
    header_php += """</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
"""
    
    if body_start:
        header_php += body_start + "\n"
    
    header_php += """<header id="masthead" class="site-header">
    <div class="site-branding">
        <?php
        if (has_custom_logo()) {
            the_custom_logo();
        } else {
            ?>
            <h1 class="site-title"><a href="<?php echo esc_url(home_url('/')); ?>"><?php bloginfo('name'); ?></a></h1>
            <?php
        }
        ?>
    </div>
    <nav id="site-navigation" class="main-navigation">
        <?php
        wp_nav_menu(array(
            'theme_location' => 'primary',
            'menu_id' => 'primary-menu',
        ));
        ?>
    </nav>
</header>
"""
    
    with open(output_path / "header.php", 'w', encoding='utf-8') as f:
        f.write(header_php)

def create_footer_php(output_path, html_files, website_path):
    """Create footer.php from HTML files"""
    body_end = extract_body_end(html_files, website_path)
    
    footer_php = """<footer id="colophon" class="site-footer">
    <div class="site-info">
        <p>&copy; <?php echo date('Y'); ?> <?php bloginfo('name'); ?>. All rights reserved.</p>
    </div>
</footer>
"""
    
    if body_end:
        footer_php += "<!-- Original footer content -->\n" + body_end + "\n"
    
    footer_php += """<?php wp_footer(); ?>
</body>
</html>
"""
    
    with open(output_path / "footer.php", 'w', encoding='utf-8') as f:
        f.write(footer_php)

def extract_body_start(html_files, website_path):
    """Extract opening body content"""
    for html_file in html_files[:1]:
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # Extract content after <body> tag but before main content
                body_match = re.search(r'<body[^>]*>(.*?)(?:<main|<div|<section|<article)', content, re.DOTALL | re.IGNORECASE)
                if body_match:
                    return body_match.group(1).strip()
        except:
            pass
    return ""

def extract_body_end(html_files, website_path):
    """Extract closing body content"""
    for html_file in html_files[:1]:
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # Extract content before </body> tag
                body_match = re.search(r'(</main>|</div>|</section>|</article>)(.*?)</body>', content, re.DOTALL | re.IGNORECASE)
                if body_match:
                    return body_match.group(2).strip()
        except:
            pass
    return ""

def clean_head_content(head_content):
    """Clean head content, removing duplicates and WordPress-handled tags"""
    # Remove charset and viewport as WordPress handles these
    cleaned = re.sub(r'<meta\s+charset[^>]*>', '', head_content, flags=re.IGNORECASE)
    cleaned = re.sub(r'<meta\s+name=["\']viewport["\'][^>]*>', '', cleaned, flags=re.IGNORECASE)
    # Keep other meta tags, links, and scripts
    return cleaned.strip()

def create_screenshot_placeholder(output_path):
    """Create a placeholder screenshot.png"""
    # Create a simple text file as placeholder (actual image would require PIL)
    # User can replace this with actual screenshot
    pass

