#!/usr/bin/env python3
"""Generate PrismMLX README translations while preserving technical content."""
from pathlib import Path
import json
import re
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "README.md"
LOCALES = {
    "zh-CN": "zh-CN",
    "ja": "ja",
    "ko": "ko",
    "es": "es",
    "fr": "fr",
    "de": "de",
    "it": "it",
    "pt-BR": "pt",
    "ru": "ru",
    "uk": "uk",
    "pl": "pl",
    "tr": "tr",
    "ar": "ar",
    "hi": "hi",
    "bn": "bn",
    "vi": "vi",
    "id": "id",
    "th": "th",
    "he": "he",
}
LANG_NAMES = {
    "English": "en",
    "简体中文": "zh-CN",
    "日本語": "ja",
    "한국어": "ko",
    "Español": "es",
    "Français": "fr",
    "Deutsch": "de",
    "Italiano": "it",
    "Português (Brasil)": "pt-BR",
    "Русский": "ru",
    "Українська": "uk",
    "Polski": "pl",
    "Türkçe": "tr",
    "العربية": "ar",
    "हिन्दी": "hi",
    "বাংলা": "bn",
    "Tiếng Việt": "vi",
    "Bahasa Indonesia": "id",
    "ไทย": "th",
    "עברית": "he",
}
LANGUAGE_SELECTOR = re.compile(
    r'<p align="center">\n  <b>English</b> ·.*?</p>', re.S)
PROTECTED_TERMS = (
    "PrismMLX",
    "oMLX",
    "Ollama",
    "Hugging Face",
    "OpenAI",
    "Apple silicon",
    "Apple A18 Pro",
    "MacBook Neo",
    "M5 Ultra",
    "LFM3",
    "DFlash",
    "OptiQ",
    "Python 3.12",
    "Python",
    "macOS",
    "MLX",
    "tokens/s",
)


class Protect:
    def __init__(self):
        self.values = []

    def add(self, value):
        token = f"991{len(self.values):09d}"
        self.values.append(value)
        return token

    def restore(self, text):
        for index in range(len(self.values) - 1, -1, -1):
            value = self.values[index]
            exact = f"991{index:09d}"
            text = text.replace(exact, value)
        return text


def translate(text, language):
    query = urlencode({
        "client": "gtx",
        "sl": "en",
        "tl": language,
        "dt": "t",
        "q": text,
    })
    url = f"https://translate.googleapis.com/translate_a/single?{query}"
    error = None
    for attempt in range(4):
        try:
            with urlopen(url, timeout=60) as response:
                payload = json.load(response)
            return "".join(part[0] for part in payload[0])
        except HTTPError as caught:
            if caught.code == 429:
                time.sleep(12 * (attempt + 1))
            else:
                time.sleep(1.5 * (attempt + 1))
            error = caught
        except Exception as caught:
            error = caught
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"translation failed: {error}")


def protect_markdown(text, protect=None):
    protect = protect or Protect()

    def protect_pattern(pattern, value, flags=0):
        nonlocal text
        text = re.sub(pattern, lambda match: protect.add(match.group(0)),
                      text, flags=flags)

    protect_pattern(r"```[^\n]*\n.*?```", None, re.S)
    protect_pattern(r"`[^`\n]+`", None)
    protect_pattern(r"<[^>]+>", None)
    protect_pattern(r"(?m)^[\s|:\-]+$", None)
    protect_pattern(r"(?<=\]\()[^)\n]+(?=\))", None)
    protect_pattern(r"https?://[^\s)>\]]+", None)
    return text, protect


def prepare_markdown(text):
    protect = Protect()
    text = LANGUAGE_SELECTOR.sub(
        lambda match: protect.add(match.group(0)), text, count=1)
    for term in PROTECTED_TERMS:
        text = text.replace(term, protect.add(term))
    return protect_markdown(text, protect)


def translate_fields(fields, language):
    translated = []
    for field in fields:
        protect = Protect()
        for term in PROTECTED_TERMS:
            field = field.replace(term, protect.add(term))
        translated.append(protect.restore(translate(field, language).strip()))
    return translated


def chunks(markdown, limit=3500):
    paragraphs = markdown.split("\n\n")
    current = []
    current_length = 0
    for paragraph in paragraphs:
        extra = len(paragraph) + (2 if current else 0)
        if current and current_length + extra > limit:
            yield "\n\n".join(current)
            current = []
            current_length = 0
        current.append(paragraph)
        current_length += extra
    if current:
        yield "\n\n".join(current)


def language_selector(locale):
    items = []
    for label, code in LANG_NAMES.items():
        if code == "en":
            item = "<b>English</b>" if locale == "en" else '<a href="README.md">English</a>'
        elif code == locale:
            item = f"<b>{label}</b>"
        else:
            item = f'<a href="README.{code}.md">{label}</a>'
        items.append(item)
    return '<p align="center">\n  ' + " ·\n  ".join(items) + "\n</p>"


def ensure_section_anchors(markdown):
    anchors = (
        "install",
        "quick-start",
        "use-the-api",
        "serving-options",
        "models",
        "performance",
        "design",
        "documentation",
    )
    if all(f'id="{anchor}"' in markdown for anchor in anchors):
        return markdown.rstrip() + "\n"
    lines = [
        line for line in markdown.splitlines()
        if not re.fullmatch(r'<a id="[^"]+"></a>', line.strip())
    ]
    headings = [index for index, line in enumerate(lines) if line.startswith("## ")]
    if len(headings) < 9:
        raise RuntimeError("localized README lost section headings")
    for offset, anchor in reversed(list(enumerate(anchors, start=1))):
        lines.insert(headings[offset], f'<a id="{anchor}"></a>')
    return "\n".join(lines) + "\n"


def localized_header(locale, language):
    fields = (
        "High-throughput MLX inference engine.",
        "Precision-tuned for Apple silicon.",
        "Tested on MacBook Neo · Apple A18 Pro · 8 GiB unified memory",
        "M5 Ultra development is coming soon.",
        "Install",
        "Quick start",
        "API",
        "Serving options",
        "Models",
        "Performance",
        "Design",
        "Documentation",
    )
    (tagline, subtitle, tested, coming, install, quickstart, api, serving,
     models, performance, design, docs) = translate_fields(fields, language)
    nav = {
        "install": install,
        "quick-start": quickstart,
        "use-the-api": api,
        "serving-options": serving,
        "models": models,
        "performance": performance,
        "design": design,
        "documentation": docs,
    }
    links = " ·\n  ".join(
        f'<a href="#{anchor}">{label}</a>' for anchor, label in nav.items())
    return f'''<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)"
            srcset="assets/brand/PrismMLX-wordmark-white-transparent.png">
    <img alt="PrismMLX"
         src="assets/brand/PrismMLX-wordmark-black-transparent.png"
         width="620">
  </picture>
</p>

<p align="center">
  <strong>{tagline}</strong><br>
  {subtitle}
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>{tested}</strong><br>
  {coming}
</p>

<p align="center">
  {links}
</p>

{language_selector(locale)}'''


def main():
    selected = sys.argv[1:] or list(LOCALES)
    unknown = set(selected) - set(LOCALES)
    if unknown:
        raise SystemExit(f"unknown locales: {', '.join(sorted(unknown))}")
    source = SOURCE.read_text()
    marker = "PrismMLX is an MLX inference engine"
    header, separator, body = source.partition(marker)
    if not separator:
        raise RuntimeError("README body marker not found")
    protected, protect = prepare_markdown(separator + body)
    for locale in selected:
        language = LOCALES[locale]
        translated = "\n\n".join(
            translate(chunk, language) for chunk in chunks(protected))
        translated = protect.restore(translated)
        output = ROOT / f"README.{locale}.md"
        localized = localized_header(locale, language) + "\n\n" + translated.rstrip() + "\n"
        output.write_text(ensure_section_anchors(localized))
        print(output.name)


if __name__ == "__main__":
    main()
