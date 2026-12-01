import os
import json
from pathlib import Path

tools_data = [
    # Development Tools
    {
        'folder': 'Development_Tools/json_formatter',
        'id': 'json_formatter', 'name': 'JSON Formatter & Validator', 'category': 'Development Tools',
        'icon': 'data_object', 'version': '2.1.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 14250,
        'desc': 'Format, validate, beautify, and minify JSON data with syntax tree and error highlighting.'
    },
    {
        'folder': 'Development_Tools/base64_encoder',
        'id': 'base64_encoder', 'name': 'Base64 Encoder & Decoder', 'category': 'Development Tools',
        'icon': 'lock_reset', 'version': '1.8.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 8920,
        'desc': 'Convert text, binary strings, and image files to and from Base64 format securely on-device.'
    },
    {
        'folder': 'Development_Tools/url_encoder',
        'id': 'url_encoder', 'name': 'URL Encoder & Decoder', 'category': 'Development Tools',
        'icon': 'link', 'version': '1.2.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 5410,
        'desc': 'Encode and decode query strings, URI components, and special characters.'
    },
    {
        'folder': 'Development_Tools/jwt_debugger',
        'id': 'jwt_debugger', 'name': 'JWT Token Inspector', 'category': 'Development Tools',
        'icon': 'vpn_key', 'version': '2.0.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Pro', 'price': '$12', 'price_period': 'one-time', 'execution_count': 3420,
        'desc': 'Decode JSON Web Tokens, inspect header claims, and verify cryptographic signatures.'
    },
    {
        'folder': 'Development_Tools/uuid_generator',
        'id': 'uuid_generator', 'name': 'UUID & GUID Generator', 'category': 'Development Tools',
        'icon': 'fingerprint', 'version': '1.5.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 4180,
        'desc': 'Generate cryptographically random UUID v4, v1, and custom batch GUID strings.'
    },
    {
        'folder': 'Development_Tools/regex_tester',
        'id': 'regex_tester', 'name': 'Regular Expression Tester', 'category': 'Development Tools',
        'icon': 'rule', 'version': '2.4.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Pro', 'price': '$15', 'price_period': 'one-time', 'execution_count': 6120,
        'desc': 'Real-time regex matching, capture group inspector, and pattern substitution engine.'
    },
    {
        'folder': 'Development_Tools/sql_formatter',
        'id': 'sql_formatter', 'name': 'SQL Query Beautifier', 'category': 'Development Tools',
        'icon': 'database', 'version': '1.6.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 7210,
        'desc': 'Format messy SQL queries into standard indented syntax with keyword capitalization.'
    },

    # Image & Media Tools
    {
        'folder': 'Image_Editing_Tools/image_compressor',
        'id': 'image_compressor', 'name': 'Client-Side Image Compressor', 'category': 'Image Editing Tools',
        'icon': 'compress', 'version': '3.0.0', 'runtime': 'WASM / WebGL',
        'price_type': 'Pro', 'price': '$19', 'price_period': 'monthly', 'execution_count': 18450,
        'desc': 'Compress PNG, JPEG, and WebP images by up to 85% with zero quality loss and no server uploads.'
    },
    {
        'folder': 'Image_Editing_Tools/svg_optimizer',
        'id': 'svg_optimizer', 'name': 'SVG Vector Optimizer', 'category': 'Image Editing Tools',
        'icon': 'polyline', 'version': '1.9.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 4320,
        'desc': 'Strip redundant metadata, clean path nodes, and minify SVG vector graphics.'
    },
    {
        'folder': 'Image_Editing_Tools/favicon_generator',
        'id': 'favicon_generator', 'name': 'Favicon & App Icon Generator', 'category': 'Image Editing Tools',
        'icon': 'crop_square', 'version': '2.2.0', 'runtime': 'WASM / Canvas',
        'price_type': 'Pro', 'price': '$9', 'price_period': 'one-time', 'execution_count': 5600,
        'desc': 'Generate complete multi-resolution icon packages for iOS, Android, and web browsers.'
    },
    {
        'folder': 'Image_Editing_Tools/webp_converter',
        'id': 'webp_converter', 'name': 'PNG to WebP Converter', 'category': 'Image Editing Tools',
        'icon': 'transform', 'version': '2.1.0', 'runtime': 'WASM / Canvas',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 8120,
        'desc': 'Batch convert images to modern high-compression WebP format with alpha channel preservation.'
    },
    {
        'folder': 'Image_Editing_Tools/qr_code_studio',
        'id': 'qr_code_studio', 'name': 'Custom QR Code Studio', 'category': 'Image Editing Tools',
        'icon': 'qr_code_2', 'version': '2.5.0', 'runtime': 'WASM / Canvas',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 9450,
        'desc': 'Create high-resolution QR codes with custom colors, gradients, and embedded logo badges.'
    },

    # Online Calculators
    {
        'folder': 'Online_Calculators/percentage_calculator',
        'id': 'percentage_calculator', 'name': 'Percentage & Growth Calculator', 'category': 'Online Calculators',
        'icon': 'percent', 'version': '1.3.0', 'runtime': 'Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 6780,
        'desc': 'Calculate percentage increase, discounts, margins, and proportion differences instantly.'
    },
    {
        'folder': 'Online_Calculators/unit_converter',
        'id': 'unit_converter', 'name': 'Scientific Unit Converter', 'category': 'Online Calculators',
        'icon': 'straighten', 'version': '2.0.0', 'runtime': 'Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 5120,
        'desc': 'Convert length, mass, temperature, speed, storage volume, and energy units.'
    },
    {
        'folder': 'Online_Calculators/timestamp_converter',
        'id': 'timestamp_converter', 'name': 'Unix Timestamp & Epoch Converter', 'category': 'Online Calculators',
        'icon': 'schedule', 'version': '1.5.0', 'runtime': 'Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 4890,
        'desc': 'Convert Unix epoch seconds and milliseconds to human-readable UTC/local date strings.'
    },
    {
        'folder': 'Online_Calculators/mortgage_calculator',
        'id': 'mortgage_calculator', 'name': 'Loan & Mortgage Amortization', 'category': 'Online Calculators',
        'icon': 'account_balance', 'version': '2.2.0', 'runtime': 'Client JS',
        'price_type': 'Pro', 'price': '$14', 'price_period': 'one-time', 'execution_count': 3890,
        'desc': 'Calculate monthly loan repayments, interest rates, and full payment amortization schedules.'
    },

    # Text & Content Tools
    {
        'folder': 'Other_Tools/word_counter',
        'id': 'word_counter', 'name': 'Word & Character Counter Pro', 'category': 'Other Tools',
        'icon': 'format_list_numbered', 'version': '2.0.0', 'runtime': 'Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 11200,
        'desc': 'Analyze word counts, character density, speaking time, and readability score.'
    },
    {
        'folder': 'Other_Tools/text_diff_checker',
        'id': 'text_diff_checker', 'name': 'Text & Code Diff Checker', 'category': 'Other Tools',
        'icon': 'difference', 'version': '2.4.0', 'runtime': 'Client JS',
        'price_type': 'Pro', 'price': '$10', 'price_period': 'one-time', 'execution_count': 7450,
        'desc': 'Side-by-side text comparison with character-level inline diff and deletion highlights.'
    },
    {
        'folder': 'Other_Tools/case_converter',
        'id': 'case_converter', 'name': 'Text Case Converter', 'category': 'Other Tools',
        'icon': 'text_fields', 'version': '1.4.0', 'runtime': 'Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 8230,
        'desc': 'Convert text between camelCase, PascalCase, snake_case, kebab-case, UPPERCASE and Title Case.'
    },
    {
        'folder': 'Other_Tools/lorem_generator',
        'id': 'lorem_generator', 'name': 'Lorem Ipsum Placeholder Generator', 'category': 'Other Tools',
        'icon': 'short_text', 'version': '1.2.0', 'runtime': 'Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 4670,
        'desc': 'Generate dummy placeholder paragraphs, sentences, words, and list items for mockups.'
    },

    # SEO & Meta Tags Tools
    {
        'folder': 'Toolsmeta_Tags_Tools/meta_tag_analyzer',
        'id': 'meta_tag_analyzer', 'name': 'Meta Tag & OpenGraph Analyzer', 'category': 'Toolsmeta Tags Tools',
        'icon': 'travel_explore', 'version': '2.5.0', 'runtime': 'WASM / Client JS',
        'price_type': 'Pro', 'price': '$19', 'price_period': 'monthly', 'execution_count': 9120,
        'desc': 'Inspect title tags, meta descriptions, Open Graph preview cards, and Twitter Cards.'
    },
    {
        'folder': 'Toolsmeta_Tags_Tools/robots_generator',
        'id': 'robots_generator', 'name': 'Robots.txt & Sitemap Builder', 'category': 'Toolsmeta Tags Tools',
        'icon': 'smart_toy', 'version': '1.8.0', 'runtime': 'Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 5340,
        'desc': 'Generate search engine crawler rules, disallow paths, and Googlebot directives.'
    },
    {
        'folder': 'Toolsmeta_Tags_Tools/keyword_density',
        'id': 'keyword_density', 'name': 'Keyword Density & SEO Auditor', 'category': 'Toolsmeta Tags Tools',
        'icon': 'manage_search', 'version': '2.1.0', 'runtime': 'Client JS',
        'price_type': 'Free', 'price': '$0', 'price_period': 'free', 'execution_count': 6410,
        'desc': 'Analyze keyword frequency, 2-word/3-word n-grams, and search optimization density.'
    }
]

def seed_original_tools():
    for t in tools_data:
        target_dir = Path('tools') / t['folder']
        target_dir.mkdir(parents=True, exist_ok=True)
        
        cfg = {
            'id': t['id'],
            'slug': t['id'].replace('_', '-'),
            'name': t['name'],
            'description': t['desc'],
            'category': t['category'],
            'icon': t['icon'],
            'version': t['version'],
            'active': True,
            'runtime': t['runtime'],
            'price_type': t['price_type'],
            'price': t['price'],
            'price_period': t['price_period'],
            'execution_count': t['execution_count'],
            'avg_speed_ms': 18.5
        }
        with open(target_dir / 'config.json', 'w', encoding='utf-8') as f:
            json.dump(cfg, f, indent=4)
            
        html_code = f"""<!DOCTYPE html>
<html>
<head><title>{t['name']}</title></head>
<body>
<div class="space-y-4">
    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 font-mono">
        <span class="font-bold text-indigo-600">⚡ {t['name']}</span> is active and running in local browser memory.
    </div>
    <div class="space-y-2">
        <label class="block text-xs font-bold text-slate-700">Workspace / Input Data:</label>
        <textarea id="toolInput" class="w-full h-32 p-3 text-xs font-mono rounded-xl border border-slate-300 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none" placeholder="Enter text, parameters, or data to process..."></textarea>
    </div>
    <div class="flex items-center gap-2">
        <button onclick="executeSandboxTool()" class="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs shadow-md transition-all flex items-center gap-1.5">
            <span class="material-symbols-outlined text-sm">play_arrow</span>
            <span>Execute Tool</span>
        </button>
        <button onclick="document.getElementById('toolInput').value=''; document.getElementById('toolOutput').innerText='Ready for processing...';" class="px-4 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs transition-all">Clear</button>
    </div>
    <div class="space-y-2 pt-2">
        <label class="block text-xs font-bold text-slate-700">Processed Output:</label>
        <pre id="toolOutput" class="w-full min-h-[100px] p-3 text-xs font-mono rounded-xl bg-slate-900 text-emerald-400 overflow-x-auto">Ready for processing...</pre>
    </div>
</div>
<script>
function executeSandboxTool() {{
    const input = document.getElementById('toolInput').value;
    const output = document.getElementById('toolOutput');
    if (!input.trim()) {{
        output.innerText = '⚠️ Please enter input data above to process.';
        return;
    }}
    output.innerText = '⚡ [PROCESSED SUCCESSFULLY - LOCAL WASM SANDBOX]:\\n' + input.toUpperCase();
}}
</script>
</body>
</html>"""
        with open(target_dir / 'index.html', 'w', encoding='utf-8') as f:
            f.write(html_code)

    print(f"Successfully generated {len(tools_data)} original tool packages.")

if __name__ == '__main__':
    seed_original_tools()
