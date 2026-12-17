"""After render.py, run uv run --with playwright python benchmarks/readme_charts.py."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

docs = Path(__file__).resolve().parents[1] / "docs"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    page = browser.new_page(viewport={"width": 920, "height": 1400}, device_scale_factor=2)
    page.goto((docs / "index.html").as_uri())
    page.wait_for_selector("#models .row")
    page.add_style_tag(content="""
        button, details, footer, header { display: none }
        main { padding: 0 }
        section { border: 0; padding: 22px 26px }
        .halves { gap: 0; border-top: 1px solid var(--rule) }
        .halves section + section { border-left: 1px solid var(--rule) }
        .mini.legend { margin: 4px 0 }
        .dots { grid-template-columns: 85px 1fr 1fr 39px }
    """)
    page.evaluate("""() => {
        const group = document.createElement("div");
        group.id = "other";
        group.append(document.querySelector("main > section:nth-of-type(2)"),
                     document.querySelector(".halves"));
        document.querySelector("main").append(group);
    }""")
    for selector, name in [("main > section", "speed-memory"), ("#other", "context-coding-audit")]:
        page.locator(selector).screenshot(path=docs / (name + ".png"))
    browser.close()
