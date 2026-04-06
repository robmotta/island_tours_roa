import re
import unicodedata


def slugify(text):
    """Generate a URL-friendly slug from text."""
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
    text = re.sub(r'[^\w\s-]', '', text.lower())
    return re.sub(r'[-\s]+', '-', text).strip('-')


def format_price(price):
    """Format a price as currency string."""
    return f"${float(price):,.2f}"
