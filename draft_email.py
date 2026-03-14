"""
draft_email.py — Phase 5: Create an email draft (.eml) with the weekly pulse note.
"""

import os
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import config


def _md_to_html(md_text: str) -> str:
    """Lightweight Markdown → HTML for email body."""
    import re
    html = md_text

    # Headers
    html = re.sub(r"^### (.+)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)
    html = re.sub(r"^## (.+)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
    html = re.sub(r"^# (.+)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)

    # Bold & italic
    html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)
    html = re.sub(r"\*(.+?)\*", r"<em>\1</em>", html)

    # Blockquotes
    html = re.sub(r"^> (.+)$", r'<blockquote style="border-left:3px solid #5b21b6;padding-left:12px;color:#4a5568;margin:8px 0;">\1</blockquote>', html, flags=re.MULTILINE)

    # Bullet lists
    html = re.sub(r"^- (.+)$", r"<li>\1</li>", html, flags=re.MULTILINE)
    html = re.sub(r"(<li>.*</li>\n?)+", lambda m: f"<ul>{m.group(0)}</ul>", html)

    # Numbered lists
    html = re.sub(r"^\d+\.\s+(.+)$", r"<li>\1</li>", html, flags=re.MULTILINE)

    # Horizontal rule
    html = html.replace("---", "<hr>")

    # Line breaks
    html = html.replace("\n\n", "</p><p>").replace("\n", "<br>")

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:'Segoe UI',Arial,sans-serif;max-width:640px;margin:0 auto;padding:20px;color:#1a202c;">
<p>{html}</p>
</body>
</html>"""


def draft(note_text: str = None) -> str:
    """Create an .eml email draft containing the weekly pulse note."""
    print("\n📧 PHASE 5 — Drafting Email")

    if note_text is None:
        with open(config.WEEKLY_NOTE_PATH, "r", encoding="utf-8") as f:
            note_text = f.read()

    week_str = datetime.now().strftime("%B %d, %Y")
    subject = config.EMAIL_SUBJECT_TPL.format(week=week_str)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = config.EMAIL_FROM
    msg["To"] = config.EMAIL_TO
    msg["Date"] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z").strip() or datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0530")

    # Plain-text part
    msg.attach(MIMEText(note_text, "plain", "utf-8"))

    # HTML part
    html_body = _md_to_html(note_text)
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    # Save .eml
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    eml_path = config.EMAIL_PATH
    with open(eml_path, "w", encoding="utf-8") as f:
        f.write(msg.as_string())
    print(f"  ✓ Email draft saved → {eml_path}")
    print(f"    Subject: {subject}")
    print(f"    To: {config.EMAIL_TO}")

    return eml_path


if __name__ == "__main__":
    draft()
