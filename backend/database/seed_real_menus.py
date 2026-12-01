"""
Seed Real Production Menus for ToolVerse Platform.
Populates the Navigation Menus table with 100% genuine, active, working routes and tool links.
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.services.menu_service import menu_service

def run():
    print("--- SEEDING REAL PRODUCTION NAVIGATION MENUS ---")
    menu_service.seed_real_production_menus(force=True)
    all_menus = menu_service.get_all_menus()
    print(f"[+] Successfully seeded {len(all_menus)} real production menu routes!")
    
    header_count = len([m for m in all_menus if m["placement"] == "header"])
    footer_quick_count = len([m for m in all_menus if m["placement"] == "footer_quick"])
    footer_legal_count = len([m for m in all_menus if m["placement"] == "footer_legal"])
    
    print(f"    - Header Navbar: {header_count} routes")
    for m in all_menus:
        if m["placement"] == "header":
            print(f"      • {m['title']} -> {m['url']} (icon: {m['icon']})")

    print(f"    - Footer Quick Suites: {footer_quick_count} routes")
    for m in all_menus:
        if m["placement"] == "footer_quick":
            print(f"      • {m['title']} -> {m['url']} (icon: {m['icon']})")

    print(f"    - Footer Legal & Trust: {footer_legal_count} routes")
    for m in all_menus:
        if m["placement"] == "footer_legal":
            print(f"      • {m['title']} -> {m['url']} (icon: {m['icon']})")

if __name__ == "__main__":
    run()
