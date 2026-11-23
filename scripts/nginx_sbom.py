#!/usr/bin/env python3
"""Chuyển components.txt (name=tag do Dockerfile ghi lại) thành CycloneDX có CPE.

nginx và các thư viện của nó được biên dịch tĩnh từ GitHub nên image không có
metadata gói nào. Tag đã giải quyết lúc build là nguồn sự thật duy nhất; một
thành phần lạ làm script thất bại để không có gì được bỏ qua âm thầm.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import uuid

# name -> (regex lấy phiên bản từ tag, các CPE, purl github)
MAP: dict[str, tuple[str, list[str], str]] = {
    "zlib": (r"^v?(.+)$", ["cpe:2.3:a:zlib:zlib:{v}:*:*:*:*:*:*:*"], "pkg:github/madler/zlib@{t}"),
    "pcre2": (r"^pcre2-(.+)$", ["cpe:2.3:a:pcre:pcre2:{v}:*:*:*:*:*:*:*"], "pkg:github/PCRE2Project/pcre2@{t}"),
    "openssl": (r"^openssl-(.+)$", ["cpe:2.3:a:openssl:openssl:{v}:*:*:*:*:*:*:*"], "pkg:github/openssl/openssl@{t}"),
    "libxml2": (r"^v?(.+)$", ["cpe:2.3:a:xmlsoft:libxml2:{v}:*:*:*:*:*:*:*"], "pkg:github/GNOME/libxml2@{t}"),
    "yajl": (r"^v?(.+)$", ["cpe:2.3:a:lloyd:yajl:{v}:*:*:*:*:*:*:*"], "pkg:github/lloyd/yajl@{t}"),
    "modsecurity": (
        r"^v?(.+)$",
        ["cpe:2.3:a:trustwave:modsecurity:{v}:*:*:*:*:*:*:*", "cpe:2.3:a:owasp:modsecurity:{v}:*:*:*:*:*:*:*"],
        "pkg:github/owasp-modsecurity/ModSecurity@{t}",
    ),
    "modsecurity-nginx": (
        r"^v?(.+)$",
        ["cpe:2.3:a:trustwave:modsecurity-nginx:{v}:*:*:*:*:*:*:*"],
        "pkg:github/owasp-modsecurity/ModSecurity-nginx@{t}",
    ),
    "nginx": (
        r"^release-(.+)$",
        ["cpe:2.3:a:f5:nginx:{v}:*:*:*:*:*:*:*", "cpe:2.3:a:nginx:nginx:{v}:*:*:*:*:*:*:*"],
        "pkg:github/nginx/nginx@{t}",
    ),
    "crs": (
        r"^v?(.+)$",
        [
            "cpe:2.3:a:owasp:modsecurity_core_rule_set:{v}:*:*:*:*:*:*:*",
            "cpe:2.3:a:coreruleset:core_rule_set:{v}:*:*:*:*:*:*:*",
        ],
        "pkg:github/coreruleset/coreruleset@{t}",
    ),
}


def build(text: str) -> dict:
    components = []
    seen: set[str] = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, _, tag = line.partition("=")
        if name not in MAP or not tag:
            raise SystemExit(f"unknown or empty component (add it to MAP in nginx_sbom.py): {line}")
        pattern, cpes, purl = MAP[name]
        match = re.match(pattern, tag)
        if not match:
            raise SystemExit(f"cannot derive a version for {name} from tag {tag!r}")
        version = match.group(1)
        seen.add(name)
        for index, cpe in enumerate(cpes):
            components.append(
                {
                    "type": "library",
                    "bom-ref": f"{name}-{index}",
                    "name": name,
                    "version": version,
                    "purl": purl.format(t=tag),
                    "cpe": cpe.format(v=version),
                }
            )
    missing = sorted(set(MAP) - seen)
    if missing:
        raise SystemExit(f"components.txt is missing: {', '.join(missing)}")
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{uuid.uuid4()}",
        "version": 1,
        "metadata": {"component": {"type": "container", "name": "nginx-distroless", "bom-ref": "root"}},
        "components": components,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("components", type=pathlib.Path)
    parser.add_argument("-o", "--output", type=pathlib.Path, required=True)
    args = parser.parse_args()
    document = build(args.components.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(f"{len(document['components'])} components -> {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
