from html.parser import HTMLParser
import re
from typing import Optional


class SafeHTMLSanitizer(HTMLParser):
    """
    Strict allowlist-based HTML sanitizer for rich editorial content.
    Permits rich text formatting, headings, lists, tables, links, and inline images,
    while removing executable scripts, event handlers, and unsafe protocols.
    """
    ALLOWED_TAGS = {
        'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'ul', 'ol', 'li', 'strong', 'b', 'em', 'i', 'u', 's', 'strike', 'del',
        'sub', 'sup', 'mark',
        'a', 'blockquote', 'code', 'pre', 'br', 'hr', 'div', 'span',
        'table', 'thead', 'tbody', 'tfoot', 'tr', 'th', 'td', 'caption',
        'img', 'figure', 'figcaption'
    }

    ALLOWED_ATTRS = {
        'href', 'title', 'target', 'class', 'id', 'rel',
        'src', 'alt', 'width', 'height', 'style', 'loading', 'align',
        'colspan', 'rowspan', 'border'
    }

    VOID_TAGS = {'br', 'hr', 'img'}
    DISALLOWED_CONTENT_TAGS = {'script', 'style', 'iframe', 'object', 'embed', 'applet', 'noscript', 'template'}

    # Safe CSS properties allowed in style attributes
    ALLOWED_CSS_PROPS = {
        'text-align', 'float', 'display', 'max-width', 'min-width', 'width', 'height',
        'margin', 'margin-left', 'margin-right', 'margin-top', 'margin-bottom',
        'padding', 'padding-left', 'padding-right', 'padding-top', 'padding-bottom',
        'color', 'background-color', 'border', 'border-radius',
        'font-family', 'font-size', 'font-weight', 'font-style', 'text-decoration', 'vertical-align',
        'aspect-ratio', 'object-fit'
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.result = []
        self.skip_depth = 0

    def _sanitize_style(self, style_str: str) -> str:
        """Filter inline CSS to allow only safe styling properties."""
        if not style_str:
            return ""
        clean_rules = []
        for rule in style_str.split(';'):
            if ':' not in rule:
                continue
            prop, val = rule.split(':', 1)
            prop = prop.strip().lower()
            val = val.strip()
            # Block dangerous functions, expressions, and behaviors
            val_lower = val.lower()
            if any(bad in val_lower for bad in ('expression', 'behavior', 'javascript', 'vbscript', '-moz-binding', 'url(')):
                continue
            if prop in self.ALLOWED_CSS_PROPS:
                clean_rules.append(f"{prop}: {val}")
        return '; '.join(clean_rules)

    def handle_starttag(self, tag, attrs):
        tag_lower = tag.lower()
        if tag_lower in self.DISALLOWED_CONTENT_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth > 0:
            return

        if tag_lower in self.ALLOWED_TAGS:
            clean_attrs = []
            has_target_blank = False
            has_rel = False
            has_loading = False

            for k, v in attrs:
                k_lower = k.lower().strip()
                # Strictly reject any event handler attribute (onload, onclick, onerror, onmouseover, etc.)
                if k_lower.startswith('on'):
                    continue
                if k_lower in self.ALLOWED_ATTRS:
                    v_str = str(v or '').strip()

                    # 1. Href sanitization
                    if k_lower == 'href':
                        v_lower = v_str.lower().replace(' ', '').replace('\t', '')
                        if v_lower.startswith(('javascript:', 'vbscript:', 'data:', 'file:')):
                            continue
                        if not re.match(r'^(https?://|/|#|mailto:)', v_str, re.IGNORECASE):
                            continue

                    # 2. Img src sanitization
                    if k_lower == 'src':
                        v_lower = v_str.lower().replace(' ', '').replace('\t', '')
                        if v_lower.startswith(('javascript:', 'vbscript:', 'file:')):
                            continue
                        # Allow web protocols, absolute paths, or safe data image URIs
                        if not (v_lower.startswith(('https://', 'http://', '/')) or v_lower.startswith('data:image/')):
                            continue

                    # 3. Style sanitization
                    if k_lower == 'style':
                        v_str = self._sanitize_style(v_str)
                        if not v_str:
                            continue

                    if k_lower == 'target' and v_str == '_blank':
                        has_target_blank = True
                    if k_lower == 'rel':
                        has_rel = True
                    if k_lower == 'loading':
                        has_loading = True

                    escaped_val = v_str.replace('"', '&quot;')
                    clean_attrs.append(f'{k_lower}="{escaped_val}"')

            # Force rel="noopener noreferrer" for any target="_blank"
            if has_target_blank and not has_rel:
                clean_attrs.append('rel="noopener noreferrer"')

            # Add lazy loading for images if not specified
            if tag_lower == 'img' and not has_loading:
                clean_attrs.append('loading="lazy"')

            attr_str = (' ' + ' '.join(clean_attrs)) if clean_attrs else ''
            if tag_lower in self.VOID_TAGS:
                self.result.append(f'<{tag_lower}{attr_str} />')
            else:
                self.result.append(f'<{tag_lower}{attr_str}>')

    def handle_endtag(self, tag):
        tag_lower = tag.lower()
        if tag_lower in self.DISALLOWED_CONTENT_TAGS:
            if self.skip_depth > 0:
                self.skip_depth -= 1
            return
        if self.skip_depth > 0:
            return

        if tag_lower in self.ALLOWED_TAGS and tag_lower not in self.VOID_TAGS:
            self.result.append(f'</{tag_lower}>')

    def handle_data(self, data):
        if self.skip_depth == 0:
            self.result.append(data)

    def get_clean_html(self) -> str:
        return ''.join(self.result).strip()


def sanitize_article_html(html_content: Optional[str]) -> str:
    """
    Public entrypoint for sanitizing tool editorial content.
    Returns clean HTML with only allowed formatting elements, including inline images and tables.
    """
    if not html_content or not isinstance(html_content, str):
        return ''
    parser = SafeHTMLSanitizer()
    parser.feed(html_content)
    parser.close()
    return parser.get_clean_html()
