"""
Production SEO Seeder for ToolVerse Platform.
Populates 100% genuine, production-grade SEO titles, meta descriptions,
keywords, and rich schema markup for all 64 tools.
NO DUMMY OR FAKE DATA.
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.services.database_service import DatabaseService

REAL_TOOL_SEO = {
    "age_calculator": {
        "seo_title": "Age Calculator Online - Calculate Exact Age | ToolVerse",
        "meta_description": "Calculate your exact age in years, months, weeks, days, hours, and minutes from your date of birth. Fast, 100% private, and free online tool.",
        "meta_keywords": "age calculator, calculate age online, date of birth calculator, chronological age finder, how old am i, free age calculator",
        "schema_type": "WebApplication"
    },
    "avif_to_jpg": {
        "seo_title": "AVIF to JPG Converter - Convert AVIF Online Free",
        "meta_description": "Convert AVIF images to high quality JPG format online in seconds. Zero quality loss, batch conversion support, and 100% client-side privacy.",
        "meta_keywords": "avif to jpg, convert avif to jpg, avif converter online, avif image to jpeg, free avif to jpg converter",
        "schema_type": "WebApplication"
    },
    "binary_to_text": {
        "seo_title": "Binary to Text Translator - Convert Binary to ASCII",
        "meta_description": "Convert binary code (0s and 1s) to readable English text and ASCII instantly. Fast, free online binary decoder with real-time translation.",
        "meta_keywords": "binary to text, binary translator, decode binary, binary to english, binary to ascii converter, online binary converter",
        "schema_type": "SoftwareApplication"
    },
    "compress_image_to_10kb": {
        "seo_title": "Compress Image to 10KB Online - Free Photo Reducer",
        "meta_description": "Compress JPG, PNG, and WEBP images down to 10KB online for free. Ideal for job applications, government portals, and passport size requirements.",
        "meta_keywords": "compress image to 10kb, reduce photo to 10kb, resize image to 10kb online, photo compressor 10kb, jpg compressor 10kb",
        "schema_type": "WebApplication"
    },
    "compress_image_to_1mb": {
        "seo_title": "Compress Image to 1MB Online - Shrink Big Photos Free",
        "meta_description": "Compress high-resolution photos and images to under 1MB online without visible quality loss. Instant client-side compression for fast email sharing.",
        "meta_keywords": "compress image to 1mb, reduce image to 1mb, shrink photo to 1mb, resize photo below 1mb, compress image under 1mb",
        "schema_type": "WebApplication"
    },
    "compress_image_to_20kb": {
        "seo_title": "Compress Image to 20KB Online - Form Photo Compressor",
        "meta_description": "Compress image to exactly 20KB online for free. Perfect for admission forms, exam registration, and portal uploads with strict file size limits.",
        "meta_keywords": "compress image to 20kb, reduce image size to 20kb, photo resizer 20kb, online image compressor 20kb, compress photo for form",
        "schema_type": "WebApplication"
    },
    "compress_image_to_50kb": {
        "seo_title": "Compress Image to 50KB Online - Accurate Size Reducer",
        "meta_description": "Quickly reduce image file size to 50KB online. Preserves resolution and clarity while meeting government portal and web upload guidelines.",
        "meta_keywords": "compress image to 50kb, reduce photo size to 50kb, image compressor 50kb, resize jpg to 50kb, online photo reducer 50kb",
        "schema_type": "WebApplication"
    },
    "compress_jpeg_to_100kb": {
        "seo_title": "Compress JPEG to 100KB Online - Fast & Free | ToolVerse",
        "meta_description": "Compress JPEG photos to 100KB or less online. Maintain sharp details and high clarity with smart lossy compression directly in your browser.",
        "meta_keywords": "compress jpeg to 100kb, reduce jpeg size to 100kb, jpeg compressor 100kb, resize jpeg below 100kb, compress photo 100kb",
        "schema_type": "WebApplication"
    },
    "compress_jpeg_to_200kb": {
        "seo_title": "Compress JPEG to 200KB Online - Photo Size Optimizer",
        "meta_description": "Optimize and compress JPEG images to 200KB online for free. Ideal for web publishing, email attachments, and online submission forms.",
        "meta_keywords": "compress jpeg to 200kb, reduce jpeg to 200kb, resize photo to 200kb, jpeg optimizer 200kb, compress image 200kb",
        "schema_type": "WebApplication"
    },
    "compress_jpeg_to_30kb": {
        "seo_title": "Compress JPEG to 30KB Online - Precise Photo Reducer",
        "meta_description": "Compress JPEG images to under 30KB online without blurriness. Tailored for signature and passport photo requirements on public portals.",
        "meta_keywords": "compress jpeg to 30kb, reduce jpeg to 30kb, signature size reducer 30kb, photo compressor 30kb, compress image under 30kb",
        "schema_type": "WebApplication"
    },
    "compress_jpg": {
        "seo_title": "Free Online JPG Compressor - Shrink JPG File Size",
        "meta_description": "Compress JPG and JPEG photos online for free. Reduce file size up to 90% while keeping high visual quality. Private in-browser compression.",
        "meta_keywords": "compress jpg, jpg compressor online, reduce jpg file size, shrink jpeg, optimize jpg images, free image compression",
        "schema_type": "WebApplication"
    },
    "compress_png": {
        "seo_title": "Compress PNG Online - Lossless PNG Size Optimizer",
        "meta_description": "Compress PNG images online with transparent background preservation. Cut PNG file size significantly with zero quality loss and instant download.",
        "meta_keywords": "compress png, png compressor online, reduce png size, transparent png compressor, shrink png file, lossless png optimizer",
        "schema_type": "WebApplication"
    },
    "convert_to_jpg": {
        "seo_title": "Convert Image to JPG Online - Free Web Image Converter",
        "meta_description": "Convert PNG, WEBP, GIF, BMP, and TIFF images to standard JPG format online. Fast, high quality, and 100% free with no watermark.",
        "meta_keywords": "convert to jpg, image to jpg, convert png to jpg online, picture to jpeg converter, photo to jpg free, convert image online",
        "schema_type": "WebApplication"
    },
    "credit_card_generator": {
        "seo_title": "Credit Card Generator - Valid Test Numbers for Devs",
        "meta_description": "Generate valid mock credit card numbers for software testing, payment gateway sandboxes, and QA debugging with Luhn algorithm validation.",
        "meta_keywords": "credit card generator, test credit card numbers, dummy card generator for testing, sandbox credit card numbers, luhn algorithm test",
        "schema_type": "SoftwareApplication"
    },
    "crop_image": {
        "seo_title": "Crop Image Online - Free Photo Cropper & Resizer",
        "meta_description": "Crop images online for free with custom aspect ratios, circular crop, and exact pixel dimensions. Fast, responsive, and easy to use.",
        "meta_keywords": "crop image online, photo cropper, crop picture, image cutter, aspect ratio cropper, crop photo free online",
        "schema_type": "WebApplication"
    },
    "domain_age_checker": {
        "seo_title": "Domain Age Checker - Check Website Creation Date",
        "meta_description": "Check the exact age of any domain name, its registration date, expiration date, and WHOIS creation history instantly with our free SEO tool.",
        "meta_keywords": "domain age checker, check domain age, website age checker, whois domain age, domain registration date lookup, seo domain age",
        "schema_type": "WebApplication"
    },
    "domain_hosting_checker": {
        "seo_title": "Domain Hosting Checker - Find Who Hosts Any Website",
        "meta_description": "Identify the web hosting provider, server IP address, datacenter location, and nameservers of any website instantly with one click.",
        "meta_keywords": "domain hosting checker, who is hosting this site, find web host, website host lookup, check host IP address, web host finder",
        "schema_type": "WebApplication"
    },
    "facebook_video_downloader": {
        "seo_title": "Facebook Video Downloader - Download FB Videos in HD",
        "meta_description": "Download public Facebook videos and reels in high definition 1080p and 720p. Fast, free online video saver with no third-party software needed.",
        "meta_keywords": "facebook video downloader, download fb video, fb reel downloader, download facebook clips in hd, free facebook video saver",
        "schema_type": "WebApplication"
    },
    "fake_name_generator": {
        "seo_title": "Fake Name Generator - Random Identity & Profile Maker",
        "meta_description": "Generate realistic fake names, addresses, phone numbers, and complete test personas for mock testing, form validation, and creative writing.",
        "meta_keywords": "fake name generator, random name generator, fake identity generator, mock persona generator, test data generator",
        "schema_type": "SoftwareApplication"
    },
    "favicon_generator": {
        "seo_title": "Favicon Generator - Create Favicon.ico from Image",
        "meta_description": "Generate multi-size favicons (16x16, 32x32, 48x48) and Apple touch icons from any image or logo online. Free .ICO download with HTML snippet.",
        "meta_keywords": "favicon generator, create favicon ico, favicon from image, png to favicon, generate website icon, free favicon creator",
        "schema_type": "WebApplication"
    },
    "heic_to_jpg": {
        "seo_title": "HEIC to JPG Converter - Convert Apple Photos Online",
        "meta_description": "Convert iPhone and iPad HEIC / HEIF photos to high quality JPG images online. Fast batch conversion with full color and metadata preservation.",
        "meta_keywords": "heic to jpg, convert heic to jpg, apple photo converter, iphone photo to jpg, heic converter free online, heif to jpg",
        "schema_type": "WebApplication"
    },
    "heic_to_png": {
        "seo_title": "HEIC to PNG Converter - Convert iOS Photos to PNG",
        "meta_description": "Convert iOS HEIC images to transparent PNG files online in seconds. Zero compression artifacts and 100% private browser processing.",
        "meta_keywords": "heic to png, convert heic to png online, iphone heic to png, apple image to png, heic converter transparent",
        "schema_type": "WebApplication"
    },
    "hours_calculator": {
        "seo_title": "Hours Calculator - Calculate Total Work Hours & Time",
        "meta_description": "Calculate total work hours, minutes, and time card intervals between start and end times. Perfect for payroll, shifts, and freelance time tracking.",
        "meta_keywords": "hours calculator, time calculator, calculate work hours, time card calculator, shift hours calculator, total hours worked",
        "schema_type": "WebApplication"
    },
    "html_viewer": {
        "seo_title": "HTML Viewer & Live Editor - Real-Time Code Preview",
        "meta_description": "View, format, beautify, and preview HTML code in real time with an interactive side-by-side sandbox. Instant syntax highlighting and error detection.",
        "meta_keywords": "html viewer, html live preview, online html editor, html beautifier, inspect html code, run html online",
        "schema_type": "SoftwareApplication"
    },
    "image_compressor": {
        "seo_title": "Universal Image Compressor - Compress JPG, PNG, WEBP",
        "meta_description": "Compress images online without losing quality. Universal photo optimizer supporting JPG, PNG, WEBP, and GIF with custom compression sliders.",
        "meta_keywords": "image compressor, photo compressor, compress image online, photo optimizer, reduce image file size, shrink pictures free",
        "schema_type": "WebApplication"
    },
    "instagram_video_downloader": {
        "seo_title": "Instagram Video Downloader - Save Reels & Clips HD",
        "meta_description": "Download Instagram Reels, public post videos, and IGTV clips in original HD MP4 format. Free online Instagram downloader with zero signup.",
        "meta_keywords": "instagram video downloader, download insta reels, save instagram video, ig video downloader, download reels in hd online",
        "schema_type": "WebApplication"
    },
    "jpeg_optimizer": {
        "seo_title": "JPEG Optimizer Online - Balance Quality & File Size",
        "meta_description": "Fine-tune compression levels and optimize JPEG photos for the web. Maximize page speed scores by serving ultra-lightweight JPEG images.",
        "meta_keywords": "jpeg optimizer, optimize jpeg online, jpeg compressor, compress photo for web, speed up jpeg, reduce jpeg bytes",
        "schema_type": "WebApplication"
    },
    "jpeg_to_svg": {
        "seo_title": "JPEG to SVG Converter - Vectorize Raster Images Free",
        "meta_description": "Convert JPEG raster images into scalable SVG vector graphics online. Crisp edges, scalable lines, and clean SVG code export for web design.",
        "meta_keywords": "jpeg to svg, convert jpeg to svg, vectorize image online, raster to vector converter, picture to svg, free svg converter",
        "schema_type": "WebApplication"
    },
    "jpg_to_png": {
        "seo_title": "JPG to PNG Converter - Convert JPG Images Online Free",
        "meta_description": "Convert JPG and JPEG files to transparent-ready PNG format online. High-resolution conversion, lossless output, and 100% private processing.",
        "meta_keywords": "jpg to png, convert jpg to png, jpeg to png converter, photo to png online, change jpg to png, free image converter",
        "schema_type": "WebApplication"
    },
    "jpg_to_svg": {
        "seo_title": "JPG to SVG Vector Converter - Turn Photos into Vectors",
        "meta_description": "Transform JPG images into infinitely scalable SVG vectors online. Ideal for logos, illustrations, icons, and graphic design workflows.",
        "meta_keywords": "jpg to svg, convert jpg to vector, photo to svg converter, vectorize logo online, scalable vector graphics maker",
        "schema_type": "WebApplication"
    },
    "json_viewer": {
        "seo_title": "JSON Viewer & Formatter - Validate and Format JSON",
        "meta_description": "Online JSON viewer, editor, and beautifier with collapsible tree structure, syntax coloring, real-time validation, and instant JSON minify.",
        "meta_keywords": "json viewer, json formatter, validate json online, json beautifier, json parser, inspect json tree, json validator",
        "schema_type": "SoftwareApplication"
    },
    "mb_to_kb": {
        "seo_title": "MB to KB Image Converter - Shrink Megabytes to KB",
        "meta_description": "Convert large megabyte (MB) photos down to small kilobytes (KB) online. Reduce huge camera photos to meet email and portal upload limits.",
        "meta_keywords": "mb to kb converter, convert mb to kb image, shrink photo from mb to kb, reduce photo size mb to kb online, image size reducer",
        "schema_type": "WebApplication"
    },
    "meta_tag_generator": {
        "seo_title": "SEO Meta Tag Generator - Create Google & Social Tags",
        "meta_description": "Generate Google-friendly meta titles, meta descriptions, Open Graph, and Twitter card meta tags in seconds with live preview.",
        "meta_keywords": "meta tag generator, seo meta tag creator, open graph generator, generate meta tags for website, google meta tags generator",
        "schema_type": "WebApplication"
    },
    "meta_tags_analyzer": {
        "seo_title": "Meta Tags Analyzer - Free SEO On-Page Meta Audit",
        "meta_description": "Analyze and audit website meta tags, title length, description snippet, open graph tags, and robots directives for on-page SEO excellence.",
        "meta_keywords": "meta tags analyzer, check meta tags, seo audit meta tags, inspect title and meta description, website meta tags checker",
        "schema_type": "WebApplication"
    },
    "mobile_friendly_test": {
        "seo_title": "Mobile Friendly Test - Test Website Responsiveness",
        "meta_description": "Test how easily a visitor can use your web page on a mobile device. Check viewport sizing, tap targets, and responsiveness across devices.",
        "meta_keywords": "mobile friendly test, responsive website tester, check mobile responsiveness, test site on mobile, mobile seo test",
        "schema_type": "WebApplication"
    },
    "mp4_to_gif": {
        "seo_title": "MP4 to GIF Converter - Turn Video Clips into GIFs Free",
        "meta_description": "Convert MP4, WebM, and MOV video clips into high quality animated GIFs online. Custom frame rate, resolution, and loop duration controls.",
        "meta_keywords": "mp4 to gif, convert video to gif, mp4 to animated gif, video to gif maker, online gif converter, make gif from mp4",
        "schema_type": "WebApplication"
    },
    "online_ping_website_tool": {
        "seo_title": "Online Ping Website Tool - Test Server Uptime & Ping",
        "meta_description": "Ping any website or IP address globally to test server latency, response times, network packet loss, and online availability in real time.",
        "meta_keywords": "online ping tool, ping website, check server ping, test server response time, website uptime test, network latency test",
        "schema_type": "WebApplication"
    },
    "open_graph_checker": {
        "seo_title": "Open Graph Checker - Preview Social Media Link Cards",
        "meta_description": "Inspect and debug Open Graph meta tags. Preview how links appear when shared on Facebook, Twitter/X, LinkedIn, Discord, and WhatsApp.",
        "meta_keywords": "open graph checker, og tag preview, social share debugger, inspect open graph tags, test facebook link preview",
        "schema_type": "WebApplication"
    },
    "open_graph_generator": {
        "seo_title": "Open Graph Generator - Create Social Sharing Meta Tags",
        "meta_description": "Create og:title, og:image, og:description, and og:url tags for your website to boost social click-through rates on Facebook and LinkedIn.",
        "meta_keywords": "open graph generator, create og tags, og meta generator, social sharing meta tag builder, facebook meta tag generator",
        "schema_type": "WebApplication"
    },
    "page_speed_test": {
        "seo_title": "Website Page Speed Test - Measure Load Time & Vitals",
        "meta_description": "Test your web page loading speed, Core Web Vitals, performance bottlenecks, and page size. Get actionable tips to accelerate your site.",
        "meta_keywords": "page speed test, website speed test, test site speed, core web vitals test, check page load time, analyze website performance",
        "schema_type": "WebApplication"
    },
    "photo_resizer_in_kb": {
        "seo_title": "Photo Resizer in KB - Resize Image by Target File Size",
        "meta_description": "Resize and compress photos to an exact target file size in KB. Ideal for passport photos, visa applications, and student admission forms.",
        "meta_keywords": "photo resizer in kb, resize image in kb, photo size converter in kb, target size image resizer, compress photo to exact kb",
        "schema_type": "WebApplication"
    },
    "png_to_ico": {
        "seo_title": "PNG to ICO Converter - Create Windows Favicon Icons",
        "meta_description": "Convert PNG logos and graphics to .ICO icon format online. Perfect for Windows desktop icons and website browser favicons.",
        "meta_keywords": "png to ico, convert png to ico online, png to icon converter, create ico file, favicon maker png to ico, free ico converter",
        "schema_type": "WebApplication"
    },
    "png_to_jpg": {
        "seo_title": "PNG to JPG Converter - Convert PNG to JPEG Online",
        "meta_description": "Convert PNG images to standard JPG format online with custom quality settings. Lightweight, fast, and 100% free with batch processing support.",
        "meta_keywords": "png to jpg, convert png to jpg online, png to jpeg converter, save png as jpg, change png to jpg free",
        "schema_type": "WebApplication"
    },
    "png_to_svg": {
        "seo_title": "PNG to SVG Converter - Vectorize Flat Logos & Icons",
        "meta_description": "Convert PNG raster images to scalable SVG vector format online. Clean vector path generation for logos, badges, and interface icons.",
        "meta_keywords": "png to svg, convert png to svg online, vectorize png logo, raster to svg converter, png to vector graphics free",
        "schema_type": "WebApplication"
    },
    "ptcl_speed_test": {
        "seo_title": "PTCL Speed Test - Test Broadband Internet Speed Online",
        "meta_description": "Accurately test your PTCL broadband, Flash Fiber, and mobile internet download speed, upload bandwidth, jitter, and ping latency in real time.",
        "meta_keywords": "ptcl speed test, test ptcl internet speed, ptcl broadband speed check, ptcl flash fiber speed test, internet speed test pakistan",
        "schema_type": "WebApplication"
    },
    "reduce_image_size_in_kb": {
        "seo_title": "Reduce Image Size in KB - Free Photo Size Shrinker",
        "meta_description": "Reduce the file size of any picture to your specified KB limit online. Fast, private, and automatic image size reduction for web portals.",
        "meta_keywords": "reduce image size in kb, shrink picture size in kb, lower photo size in kb, photo size reducer online, compress image to kb",
        "schema_type": "WebApplication"
    },
    "resize_image_to_100kb": {
        "seo_title": "Resize Image to 100KB Online - Free Photo Compressor",
        "meta_description": "Resize any image file to 100KB online for free. Tailored for exam forms, recruitment portals, and official document upload requirements.",
        "meta_keywords": "resize image to 100kb, compress image to 100kb online, photo resizer 100kb, reduce photo size to 100kb free",
        "schema_type": "WebApplication"
    },
    "resize_image_to_20kb": {
        "seo_title": "Resize Image to 20KB Online - Passport Photo Reducer",
        "meta_description": "Resize images and signatures to 20KB online. Fast, automated, client-side photo processing with zero data loss or upload delays.",
        "meta_keywords": "resize image to 20kb, photo resizer 20kb, shrink image to 20kb, signature size reducer 20kb, compress photo to 20kb",
        "schema_type": "WebApplication"
    },
    "resize_image_to_50kb": {
        "seo_title": "Resize Image to 50KB Online - Photo Size Optimizer",
        "meta_description": "Resize photos and graphics to under 50KB online. Perfect for online admissions, portal profiles, and document submissions with size caps.",
        "meta_keywords": "resize image to 50kb, compress photo to 50kb, photo resizer 50kb, reduce image below 50kb online free",
        "schema_type": "WebApplication"
    },
    "rgb_to_hex": {
        "seo_title": "RGB to HEX Color Converter - Color Code Translator",
        "meta_description": "Convert RGB and RGBA color values to Hexadecimal (#HEX) color codes online. Real-time live color swatch preview and one-click CSS copy.",
        "meta_keywords": "rgb to hex, convert rgb to hex, rgb to hex color converter, color code converter, hex color picker, rgb hex code finder",
        "schema_type": "WebApplication"
    },
    "robottxt": {
        "seo_title": "Robots.txt Generator & Validator - SEO Crawler Rules",
        "meta_description": "Create and validate robots.txt files for your website. Control Googlebot, Bingbot, and search engine crawler indexing rules easily.",
        "meta_keywords": "robots txt generator, create robots.txt online, robots.txt validator, search engine crawler directives, seo robots generator",
        "schema_type": "WebApplication"
    },
    "svg_converter": {
        "seo_title": "SVG Converter Online - Convert SVG to PNG & JPG Free",
        "meta_description": "Convert SVG vector files to PNG, JPG, and WEBP formats at any resolution. Crisp rendering, transparent background support, and instant download.",
        "meta_keywords": "svg converter, convert svg to png, svg to jpg online, vector to raster converter, free svg image converter",
        "schema_type": "WebApplication"
    },
    "svg_to_png": {
        "seo_title": "SVG to PNG Converter - High-Res Vector Rasterizer",
        "meta_description": "Convert SVG files to high-resolution PNG images online. Maintain razor-sharp vector details, transparency, and choose custom output dimensions.",
        "meta_keywords": "svg to png, convert svg to png online, svg rasterizer, high resolution svg to png, transparent svg to png converter",
        "schema_type": "WebApplication"
    },
    "text_to_binary": {
        "seo_title": "Text to Binary Converter - Encode ASCII to 0s and 1s",
        "meta_description": "Convert plain English text and ASCII characters into 8-bit binary code instantly. Fast, free online text-to-binary encoder with copy feature.",
        "meta_keywords": "text to binary, convert text to binary, english to binary code, ascii to binary encoder, binary translator online",
        "schema_type": "SoftwareApplication"
    },
    "tiktok_video_downloader": {
        "seo_title": "TikTok Video Downloader - Download Without Watermark",
        "meta_description": "Download TikTok videos online in HD MP4 format without watermark. Fast, free, and works on iPhone, Android, PC, and Mac with zero signup.",
        "meta_keywords": "tiktok video downloader, download tiktok without watermark, save tiktok video hd, tiktok downloader online, free tiktok saver",
        "schema_type": "WebApplication"
    },
    "twitter_card_generator": {
        "seo_title": "Twitter Card Generator - Create Meta Tags for X",
        "meta_description": "Generate summary and summary_large_image Twitter card meta tags for X. Preview card headlines, images, and descriptions before publishing.",
        "meta_keywords": "twitter card generator, create twitter cards, x card generator, summary large image generator, social meta tags for twitter",
        "schema_type": "WebApplication"
    },
    "url_shortener": {
        "seo_title": "Free URL Shortener - Create Short & Clean Web Links",
        "meta_description": "Shorten long, messy URLs into clean, easy-to-share short links instantly. Free link shortener for social media, messaging, and emails.",
        "meta_keywords": "url shortener, free link shortener, shorten url online, tiny url maker, create short link, clean link shortener",
        "schema_type": "WebApplication"
    },
    "video_downloader": {
        "seo_title": "Universal Video Downloader - Save Media Clips Online",
        "meta_description": "Download online videos from supported public platforms in Full HD MP4 format. High-speed, secure, and private browser-based video saver.",
        "meta_keywords": "video downloader, download video online, save online videos, free video saver, download web clips in mp4",
        "schema_type": "WebApplication"
    },
    "video_to_gif_converter": {
        "seo_title": "Video to GIF Maker - Convert Video to Animated GIF",
        "meta_description": "Convert MP4, WebM, and AVI videos into animated GIFs online for free. Set custom start/end time, dimensions, and frame rate with live preview.",
        "meta_keywords": "video to gif, convert video to gif online, video to animated gif maker, mp4 to gif, make gif from video free",
        "schema_type": "WebApplication"
    },
    "webp_to_png": {
        "seo_title": "WEBP to PNG Converter - Convert WEBP to PNG Free",
        "meta_description": "Convert Google WEBP images to standard transparent PNG files online in seconds. Lossless quality, fast processing, and 100% private in browser.",
        "meta_keywords": "webp to png, convert webp to png online, webp image to png, save webp as png, free webp to png converter",
        "schema_type": "WebApplication"
    },
    "website_page_snooper": {
        "seo_title": "Website Page Snooper - Inspect Site Tech & Headers",
        "meta_description": "Inspect HTTP response headers, tech stack frameworks, server environment, and source code of any public web page online.",
        "meta_keywords": "website page snooper, inspect website headers, view http response headers, check website tech stack, web page analyzer",
        "schema_type": "WebApplication"
    },
    "website_seo_score_checker": {
        "seo_title": "Website SEO Score Checker - Free Technical SEO Audit",
        "meta_description": "Check and audit website SEO score, on-page factors, headings, meta tags, and mobile readiness. Get actionable recommendations to rank higher.",
        "meta_keywords": "website seo score checker, check website seo, free seo audit tool, test seo score online, website seo analyzer, on page seo audit",
        "schema_type": "WebApplication"
    },
    "xml_sitemap_generator": {
        "seo_title": "XML Sitemap Generator - Create Google sitemap.xml",
        "meta_description": "Generate Google-compliant XML sitemaps for your website instantly. Include priority tags, change frequency, and export ready-to-use sitemap.xml.",
        "meta_keywords": "xml sitemap generator, create sitemap xml, free sitemap generator, generate sitemap for google, sitemap creator online",
        "schema_type": "WebApplication"
    },
    "youtube_video_downloader": {
        "seo_title": "YouTube Video Downloader - Save YouTube Videos in HD",
        "meta_description": "Download public YouTube videos and audio in 1080p, 720p, and MP3 formats online. Fast, secure, and free with no software installation required.",
        "meta_keywords": "youtube video downloader, download youtube video, youtube to mp4, save youtube video hd, free youtube downloader online",
        "schema_type": "WebApplication"
    }
}


def seed_all_seo():
    db = DatabaseService()
    print("Starting production SEO seeding for all tools...")
    tools = db.get_all_tools()
    print(f"Total tools in registry: {len(tools)}")

    updated_count = 0
    for t in tools:
        t_id = t["id"]
        slug = t["slug"]
        seo_data = REAL_TOOL_SEO.get(t_id)

        if not seo_data:
            # Fallback if a new tool was added
            name = t["name"]
            cat = t["category"]
            seo_data = {
                "seo_title": f"{name} Online - Free {cat} Tool | ToolVerse",
                "meta_description": f"Use {name} online for free. Fast, private, client-side {cat} utility with instant execution and zero sign-up required.",
                "meta_keywords": f"{name.lower()}, free online tool, {cat.lower()}, toolverse",
                "schema_type": "WebApplication"
            }

        payload = {
            "seo_title": seo_data["seo_title"],
            "meta_description": seo_data["meta_description"],
            "meta_keywords": seo_data["meta_keywords"],
            "canonical_url": f"/tool/{slug}",
            "robots_meta": "index, follow",
            "schema_type": seo_data.get("schema_type", "WebApplication")
        }

        db.update_tool_seo(t_id, payload)
        updated_count += 1

    # Update Global Platform SEO to clean, production-grade defaults
    global_seo_payload = {
        "meta_title": "ToolVerse - 68+ Free Online Developer, Media & Web Utilities",
        "meta_description": "Fast, private, client-side developer tools, image compressors, PDF utilities, converters, and calculators with zero cloud tracking and zero lag.",
        "meta_keywords": "developer tools, online utilities, image compressor, pdf converter, json formatter, speed test, client side tools, toolverse",
        "site_title_format": "{title} - ToolVerse",
        "canonical_domain": "https://museai-tools.com",
        "robots_indexing": "index, follow",
        "og_image_url": "/static/img/og-preview.jpg",
        "twitter_handle": "@toolverse",
        "google_site_verification": "",
        "bing_site_verification": "",
        "google_analytics_id": "",
        "robots_custom_rules": "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/\nDisallow: /static/temp/"
    }
    db.update_settings(global_seo_payload)

    print(f"Successfully seeded SEO for {updated_count} tools!")
    stats = db.get_seo_overview_stats()
    print("SEO Health Stats:", stats)


if __name__ == "__main__":
    seed_all_seo()
