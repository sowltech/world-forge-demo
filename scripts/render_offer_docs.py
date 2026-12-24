"""Build and check the four static offer documents without a runtime dependency."""
from __future__ import annotations

import argparse
from html import escape
from pathlib import Path

OFFER = Path(__file__).resolve().parents[1] / "offer"
DOCUMENTS = ("checkout-options", "customer-brief-template", "delivery-sample", "terms")
ENQUIRY = "https://github.com/sowltech/world-forge-demo/issues/new?template=customer_delivery_request.md"


def render(name: str) -> str:
    lines = (OFFER / f"{name}.md").read_text(encoding="utf-8").splitlines()
    if not lines or not lines[0].startswith("# "):
        raise ValueError(f"{name}: expected a heading")
    title = escape(lines[0][2:])
    body = []
    in_list = False
    for line in lines[1:] + [""]:
        if line.startswith("- "):
            if not in_list:
                body.append("<ul>")
                in_list = True
            body.append(f"  <li>{escape(line[2:])}</li>")
            continue
        if in_list:
            body.append("</ul>")
            in_list = False
        if not line:
            continue
        if line.startswith("## "):
            body.append(f"<h2>{escape(line[3:])}</h2>")
        elif line.startswith("> **") and "**" in line[4:]:
            heading, _, rest = line[4:].partition("**")
            body.append(f"<blockquote><strong>{escape(heading)}</strong>{escape(rest)}</blockquote>")
        elif line == f"[Open a public enquiry on GitHub]({ENQUIRY})":
            body.append(f'<p><a class="button primary" href="{ENQUIRY}">Open a public enquiry on GitHub</a></p>')
        elif line.startswith("#") or "](" in line:
            raise ValueError(f"{name}: unsupported heading or link")
        else:
            body.append(f"<p>{escape(line)}</p>")

    content = "\n".join("      " + line for line in body)
    download = ('\n        <a class="button" href="./customer-brief-template.md" download>Download brief (.md)</a>'
                if name == "customer-brief-template" else "")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | World Forge</title>
  <link rel="stylesheet" href="./styles.css">
</head>
<body>
  <main class="shell">
    <article class="card document">
      <h1>{title}</h1>
      <nav class="actions" aria-label="Offer links">
        <a class="button" href="./">Back to the offer</a>{download}
      </nav>
{content}
    </article>
  </main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the published HTML without writing")
    check = parser.parse_args().check
    for name in DOCUMENTS:
        target = OFFER / f"{name}.html"
        content = render(name)
        if check:
            if not target.is_file() or target.read_text(encoding="utf-8") != content:
                print(f"FAIL missing or stale: {target.name}")
                return 1
        else:
            target.write_text(content, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
