from html import escape

STYLE = """
:root{color-scheme:light dark}body{margin:0 auto;max-width:520px;padding:48px 20px;font:17px/1.6 system-ui,sans-serif}
label{display:block;margin-top:16px}input,textarea{box-sizing:border-box;width:100%;padding:10px;font:inherit}
button{margin-top:20px;padding:12px 20px;font:inherit}.error{color:#c62828}
"""


def page(title: str, body: str) -> str:
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{escape(title)}</title><style>{STYLE}</style></head><body>{body}</body></html>"
    )


def form(values: dict[str, str] | None = None, error: str = "") -> str:
    kept = {key: escape(value, quote=True) for key, value in (values or {}).items()}
    notice = f'<p class="error" role="alert">{escape(error)}</p>' if error else ""
    return page(
        "Contact us",
        f"""<h1>Contact us</h1>{notice}
<form method="post" action="/leads">
<label>Name <input name="name" required maxlength="100" autocomplete="name" value="{kept.get("name", "")}"></label>
<label>Email <input name="email" type="email" required maxlength="254" autocomplete="email" value="{kept.get("email", "")}"></label>
<label>Message <textarea name="message" required maxlength="2000" rows="5">{kept.get("message", "")}</textarea></label>
<button>Send</button></form>""",
    )
