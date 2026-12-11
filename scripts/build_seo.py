#!/usr/bin/env python3
"""Sync static crawlable node rows, zh/index.html, and sitemap.xml from index.html + nodes.json."""

from datetime import datetime, timezone
import html
import json
import os
import re
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_PATH = os.path.join(ROOT, "index.html")
ZH_INDEX_PATH = os.path.join(ROOT, "zh", "index.html")
NODES_PATH = os.path.join(ROOT, "nodes.json")
SITEMAP_PATH = os.path.join(ROOT, "sitemap.xml")

IPV4_RE = re.compile(r"^(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?$")


def is_ip(host: str) -> bool:
    host = (host or "").strip()
    if IPV4_RE.match(host):
        return True
    cleaned = host.lstrip("[").split("]")[0]
    return ":" in cleaned and bool(re.fullmatch(r"[0-9a-fA-F:]+", cleaned))


def parse_node(net: str, raw_url: str, web_set: set) -> dict:
    parsed = urlparse(raw_url)
    protocol = f"{parsed.scheme}:" if parsed.scheme else "http:"
    hostname = parsed.hostname or raw_url.replace("https://", "").replace("http://", "").split("/")[0].split(":")[0]
    port = str(parsed.port) if parsed.port else ("443" if protocol == "https:" else "80")
    host = parsed.netloc or hostname
    return {
        "net": net,
        "u": raw_url,
        "h": host,
        "hostname": hostname,
        "port": port,
        "tls": protocol == "https:",
        "cors": raw_url in web_set,
        "isPinned": net == "clear" and "xmr.support" in hostname,
    }


def render_static_rows(nodes: list, net: str, lang: str, limit: int = 15) -> str:
    labels = {
        "en": {"rec": "Recommended", "tls": "HTTPS", "http": "HTTP", "cors": "CORS", "copy": "Copy", "setup": "Wallet Setup"},
        "zh": {"rec": "官方推荐", "tls": "HTTPS", "http": "HTTP", "cors": "CORS", "copy": "复制", "setup": "钱包配置"},
    }[lang]
    rows = []
    for r in nodes[:limit]:
        safe_url = html.escape(r["u"], quote=True)
        badges = []
        if r["isPinned"]:
            badges.append(f'<span class="badge badge-rec">{labels["rec"]}</span>')
        if net == "clear":
            badges.append(
                f'<span class="badge badge-tls">{labels["tls"]}</span>'
                if r["tls"]
                else f'<span class="badge badge-http">{labels["http"]}</span>'
            )
        if r["cors"]:
            badges.append(f'<span class="badge badge-cors">{labels["cors"]}</span>')
        badges.append(f'<span class="badge badge-port">:{html.escape(r["port"])}</span>')
        tr_cls = ' class="pinned"' if r["isPinned"] else ""
        rows.append(
            f'                <tr{tr_cls}>\n'
            f'                  <td>\n'
            f'                    <div class="node-main">\n'
            f'                      <button type="button" class="node-url" data-url="{safe_url}" onclick="selectNodeByUrl(this.dataset.url)">{safe_url}</button>\n'
            f'                      <div class="badges">{"".join(badges)}</div>\n'
            f'                    </div>\n'
            f'                  </td>\n'
            f'                  <td>\n'
            f'                    <div class="row-actions">\n'
            f'                      <button type="button" class="btn btn-sm" data-url="{safe_url}" onclick="copyText(this.dataset.url, this)">{labels["copy"]}</button>\n'
            f'                      <button type="button" class="btn btn-sm" data-url="{safe_url}" onclick="selectNodeByUrl(this.dataset.url)">{labels["setup"]}</button>\n'
            f'                    </div>\n'
            f'                  </td>\n'
            f'                </tr>'
        )
    return "\n".join(rows)


def replace_static_section(content: str, net: str, rows_html: str) -> str:
    pattern = re.compile(
        rf"(<!-- STATIC_NODES_START:{net} -->).*?(<!-- STATIC_NODES_END:{net} -->)",
        re.S,
    )
    return pattern.sub(lambda m: f"{m.group(1)}\n{rows_html}\n                {m.group(2)}", content)


def extract_zh_i18n(src: str) -> dict:
    """Parse simple key: string / template literals from the zh block in index.html."""
    m = re.search(r"\bzh:\s*\{(.*?)\n      \}\n    \};", src, re.S)
    if not m:
        raise RuntimeError("Could not locate i18n.zh block in index.html")
    body = m.group(1)
    result = {}
    pos = 0
    key_re = re.compile(r"^\s*([a-z0-9_]+):\s*", re.M)
    while True:
        km = key_re.search(body, pos)
        if not km:
            break
        key = km.group(1)
        idx = km.end()
        quote = body[idx]
        if quote not in ('"', "`", "'"):
            pos = idx + 1
            continue
        i = idx + 1
        chars = []
        while i < len(body):
            ch = body[i]
            if ch == "\\" and i + 1 < len(body):
                nxt = body[i + 1]
                chars.append('"' if nxt == '"' else nxt)
                i += 2
                continue
            if ch == quote:
                break
            chars.append(ch)
            i += 1
        result[key] = "".join(chars)
        pos = i + 1
    return result


def build_zh_html(en_src: str, grouped: dict) -> str:
    zh = extract_zh_i18n(en_src)
    out = en_src

    out = out.replace(
        '<html lang="en">',
        '<html lang="zh-Hans" data-default-lang="zh" data-nodes-url="../nodes.json">',
        1,
    )
    out = out.replace(
        "<title>Monero Nodes: Live XMR Public Nodes List & RPC Status</title>",
        "<title>门罗币公共节点 (Monero Nodes)：实时 XMR 远程节点列表与 RPC 状态</title>",
        1,
    )
    out = out.replace(
        'content="Discover reliable and fast Monero public nodes. Our live XMR node status dashboard helps you filter active remote nodes across clearnet, Tor onion, and I2P."',
        'content="快速查找稳定可用的门罗币 (Monero) 公共远程节点。实时 XMR 节点列表，支持明网、Tor 洋葱和 I2P 过滤与钱包一键连接配置。"',
        1,
    )
    out = out.replace(
        'content="monero nodes, monero public nodes, xmr nodes, monero remote node, monero node list, public monero node, onion monero nodes, xmr public nodes, monero rpc nodes, xmr status"',
        'content="门罗币节点, 门罗币公共节点, 门罗币远程节点, monero nodes, xmr nodes, monero public nodes, 洋葱节点, i2p 节点, 门罗币 rpc"',
        1,
    )
    out = out.replace(
        '<link rel="preload" as="fetch" href="nodes.json" crossorigin>',
        '<link rel="preload" as="fetch" href="../nodes.json" crossorigin>',
        1,
    )
    out = out.replace(
        '<link rel="canonical" id="canonical" href="https://nodes.xmr.support/" />',
        '<link rel="canonical" id="canonical" href="https://nodes.xmr.support/zh/" />',
        1,
    )
    out = out.replace('href="site.webmanifest"', 'href="../site.webmanifest"')
    out = out.replace('href="assets/', 'href="../assets/')
    out = out.replace('src="assets/', 'src="../assets/')
    out = out.replace(
        '<meta property="og:locale" content="en_US" />\n  <meta property="og:locale:alternate" content="zh_CN" />',
        '<meta property="og:locale" content="zh_CN" />\n  <meta property="og:locale:alternate" content="en_US" />',
        1,
    )
    out = out.replace(
        '<meta property="og:site_name" content="Monero Nodes Dashboard" />',
        '<meta property="og:site_name" content="门罗币公共节点仪表板" />',
        1,
    )
    out = out.replace(
        '<meta property="og:title" content="Monero Nodes: Live Monero Public Nodes List" />',
        '<meta property="og:title" content="门罗币公共节点：实时 XMR 远程节点列表" />',
        1,
    )
    out = out.replace(
        '<meta property="og:description" content="Search and filter active Monero public nodes across clearnet, Tor onion, and I2P. Fast loading, privacy-focused, and mobile-friendly." />',
        '<meta property="og:description" content="搜索和筛选活跃的门罗币公共节点，涵盖明网、Tor 洋葱和 I2P 网络，支持钱包参数一键复制。" />',
        1,
    )
    out = out.replace(
        '<meta property="og:url" id="og-url" content="https://nodes.xmr.support/" />',
        '<meta property="og:url" id="og-url" content="https://nodes.xmr.support/zh/" />',
        1,
    )
    out = out.replace(
        '<meta name="twitter:title" content="Monero Nodes: Live Monero Public Nodes List" />',
        '<meta name="twitter:title" content="门罗币公共节点：实时 XMR 远程节点列表" />',
        1,
    )
    out = out.replace(
        '<meta name="twitter:description" content="Find reliable Monero public nodes. Live Monero node list and status view for clearnet, onion, and I2P." />',
        '<meta name="twitter:description" content="查找可靠的门罗币公共远程节点，支持明网、Tor 和 I2P 过滤。" />',
        1,
    )

    zh_ld_website = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "门罗币公共节点仪表板",
            "description": "实时查看、搜索和筛选门罗币 (Monero) 公共远程节点，支持明网、Tor 洋葱和 I2P 网络。",
            "url": "https://nodes.xmr.support/zh/",
            "inLanguage": "zh-Hans",
            "potentialAction": {
                "@type": "SearchAction",
                "target": "https://nodes.xmr.support/zh/?q={search_term_string}",
                "query-input": "required name=search_term_string",
            },
        },
        ensure_ascii=False,
        indent=2,
    )
    zh_ld_faq = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "为什么需要使用门罗币远程节点？",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "远程节点允许轻量级钱包（如 Cake Wallet、Feather、Monerujo 或简易模式下的 Monero GUI）直接连接外部节点来验证和广播交易，无需在本地下载数百 GB 的区块链数据。",
                    },
                },
                {
                    "@type": "Question",
                    "name": "如何在 Cake Wallet、Feather、Monero GUI 或 Monerujo 中连接远程节点？",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "在列表中点击任意节点打开“钱包配置”，复制节点主机名和端口粘贴到钱包的节点设置中；若端点为 https://，请开启 SSL/TLS 选项。",
                    },
                },
                {
                    "@type": "Question",
                    "name": "使用门罗币公共远程节点安全吗？",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "远程节点无法盗取您的 XMR、查看助记词或余额与收款地址；但明网节点运营者可以看到您的 IP 与广播时间，建议优先选用 HTTPS，或在 Tor / I2P 网络下连接。",
                    },
                },
            ],
        },
        ensure_ascii=False,
        indent=2,
    )

    ld_matches = list(re.finditer(r'<script type="application/ld\+json">.*?</script>', out, re.S))
    if len(ld_matches) >= 2:
        out = (
            out[: ld_matches[0].start()]
            + f'<script type="application/ld+json">\n{zh_ld_website}\n  </script>\n  <script type="application/ld+json">\n{zh_ld_faq}\n  </script>'
            + out[ld_matches[1].end() :]
        )

    # Translate static data-i18n elements in the body for crawlable Chinese HTML
    body_start = out.index("<body>")
    script_start = out.rindex("<script>")
    body_html = out[body_start:script_start]

    for key, val in zh.items():
        if key in ("lang_btn", "w_cake", "w_feather", "w_gui", "w_monerujo", "priv_safe_l", "priv_warn_l"):
            continue
        # Simple tag innerHTML replacement for single-line/compact data-i18n tags
        body_html = re.sub(
            rf'(<([a-z0-9]+)\b[^>]*\bdata-i18n="{re.escape(key)}"[^>]*>)(.*?)(</\2>)',
            lambda m, v=val: f"{m.group(1)}{v}{m.group(4)}",
            body_html,
            flags=re.S,
        )

    for key in ("w_cake", "w_feather", "w_gui", "w_monerujo"):
        if key in zh:
            body_html = re.sub(
                rf'(<div\b[^>]*\bdata-i18n="{key}"[^>]*>)(.*?)(</div>)',
                lambda m, v=zh[key]: f"{m.group(1)}\n            {v}\n          {m.group(3)}",
                body_html,
                flags=re.S,
            )

    for key in ("priv_safe_l", "priv_warn_l"):
        if key in zh:
            body_html = re.sub(
                rf'(<ul\b[^>]*\bdata-i18n="{key}"[^>]*>)(.*?)(</ul>)',
                lambda m, v=zh[key]: f"{m.group(1)}\n              {v}\n            {m.group(3)}",
                body_html,
                flags=re.S,
            )

    body_html = body_html.replace(
        'placeholder="Filter by URL, hostname, or port (press /)"',
        f'placeholder="{html.escape(zh["placeholder"], quote=True)}"',
    )
    body_html = body_html.replace("<span>中文</span>", "<span>English</span>")

    for net in ("clear", "onion", "i2p"):
        body_html = replace_static_section(body_html, net, render_static_rows(grouped[net], net, "zh"))

    return out[:body_start] + body_html + out[script_start:]


def write_sitemap(today: str) -> None:
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>https://nodes.xmr.support/</loc>
    <xhtml:link rel="alternate" hreflang="en" href="https://nodes.xmr.support/" />
    <xhtml:link rel="alternate" hreflang="zh-Hans" href="https://nodes.xmr.support/zh/" />
    <xhtml:link rel="alternate" hreflang="x-default" href="https://nodes.xmr.support/" />
    <lastmod>{today}</lastmod>
    <changefreq>hourly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://nodes.xmr.support/zh/</loc>
    <xhtml:link rel="alternate" hreflang="en" href="https://nodes.xmr.support/" />
    <xhtml:link rel="alternate" hreflang="zh-Hans" href="https://nodes.xmr.support/zh/" />
    <xhtml:link rel="alternate" hreflang="x-default" href="https://nodes.xmr.support/" />
    <lastmod>{today}</lastmod>
    <changefreq>hourly</changefreq>
    <priority>0.9</priority>
  </url>
</urlset>
"""
    with open(SITEMAP_PATH, "w", encoding="utf-8") as f:
        f.write(xml)


def main() -> None:
    with open(NODES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        en_src = f.read()

    monero = data.get("monero", {})
    web_set = set(monero.get("web_compatible") or [])
    grouped = {}
    for net in ("clear", "onion", "i2p"):
        items = []
        for u in monero.get(net) or []:
            parsed = parse_node(net, u, web_set)
            if is_ip(parsed["h"]):
                continue
            items.append(parsed)
        if net == "clear":
            if not any("xmr.support" in r["hostname"] for r in items):
                items.insert(0, parse_node("clear", "http://xmr.support:18081", web_set))
                items.insert(0, parse_node("clear", "https://xmr.support:18089", web_set))
            pinned = [r for r in items if r["isPinned"]]
            others = [r for r in items if not r["isPinned"]]
            items = pinned + others
        grouped[net] = items

    for net in ("clear", "onion", "i2p"):
        en_src = replace_static_section(en_src, net, render_static_rows(grouped[net], net, "en"))

    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(en_src)

    os.makedirs(os.path.dirname(ZH_INDEX_PATH), exist_ok=True)
    zh_html = build_zh_html(en_src, grouped)
    with open(ZH_INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(zh_html)

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    write_sitemap(today)
    print(f"Updated index.html, zh/index.html, and sitemap.xml ({today})")


if __name__ == "__main__":
    main()
