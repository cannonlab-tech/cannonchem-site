"""Create a profile page for every current lab member in people.yml who lacks one.

For each current member (other than the PI) this script makes sure that
  * people/students/<first-last>.qmd exists (an empty bio for the student to fill in), and
  * their entry in people.yml has a  page:  line pointing to it.
It never changes or deletes an existing profile page, so bios are safe.
The website build runs it automatically; you never need to run it yourself.
"""
import re
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PEOPLE = ROOT / "people.yml"
STUDENTS = ROOT / "people" / "students"

TEMPLATE = """---
title: "{name}"
listing:
  id: profile
  contents: ../../people.yml
  template: ../../_templates/profile.ejs
  include:
    name: "{name}"
---

::: {{#profile}}
:::

<!--
  BIO: replace this comment with 3 to 5 sentences about yourself, written in
  the first or third person. For example: where you're from, what you work on
  in the lab, what you enjoy outside it, and your plans after Oxy.
  Photo, major, class year and the other details live in people.yml.
-->
"""


def slug(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name).strip("-")


def main() -> int:
    text = PEOPLE.read_text()
    people = yaml.safe_load(text) or []
    STUDENTS.mkdir(parents=True, exist_ok=True)
    changed = []
    for person in people:
        name = str(person.get("name") or "").strip()
        if not name or person.get("status") != "current" or person.get("role") == "pi":
            continue
        s = slug(name)
        page_file = STUDENTS / f"{s}.qmd"
        if not page_file.exists():
            page_file.write_text(TEMPLATE.format(name=name.replace('"', '\\"')))
            changed.append(f"created {page_file.relative_to(ROOT)}")
        expected = f"/people/students/{s}.html"
        page = str(person.get("page") or "")
        if page.startswith("/people/students/") and page != expected:
            # entry was copied from another student: point it at this student's own page
            block = re.compile(r"(^- name: [\"']?" + re.escape(name) + r"[\"']?[ \t]*\n(?:[ \t]+.*\n)*?)  page: .*\n", re.M)
            text, n = block.subn(lambda m: m.group(1) + f"  page: {expected}\n", text, count=1)
            if n:
                changed.append(f"fixed the page link for {name} in people.yml")
            continue
        if not page:
            # add "page:" as the last line of this person's block in people.yml
            pattern = re.compile(
                r"(^- name: [\"']?" + re.escape(name) + r"[\"']?[ \t]*\n(?:[ \t]+.*\n)*)", re.M
            )
            text, n = pattern.subn(lambda m: m.group(1) + f"  page: /people/students/{s}.html\n", text, count=1)
            if n:
                changed.append(f"linked {name} in people.yml")
            else:
                print(f"Could not find the entry for {name} in people.yml", file=sys.stderr)
    PEOPLE.write_text(text)
    print("\n".join(changed) or "All current members already have profile pages.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
