"""Deliver explicitly selected Webmentions after the public site is deployed."""

import argparse
import hashlib
import ipaddress
import json
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

from site_content import ROOT, collect_content, BASE_URL

STATE = ROOT / "data/social/webmentions.json"
BRIDGY = "https://fed.brid.gy/"


class Links(HTMLParser):
    def __init__(self, url):
        super().__init__()
        self.url = url
        self.targets = set()
        self.endpoint = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in ("link", "a") or not attrs.get("href"):
            return
        href = urllib.parse.urljoin(self.url, attrs["href"])
        self.targets.add(href)
        if "webmention" in attrs.get("rel", "").lower().split() and not self.endpoint:
            self.endpoint = href


def public_url(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("https", "http") or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Invalid public URL")
    if parsed.port not in (None, 80, 443):
        raise ValueError("Unexpected port")
    for address in socket.getaddrinfo(parsed.hostname, parsed.port or 443):
        if not ipaddress.ip_address(address[4][0]).is_global:
            raise ValueError("Non-public destination")


class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        public_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, payload=None):
    public_url(url)
    request = urllib.request.Request(url, data=payload, headers={"User-Agent": "degeferreira.me/indieweb"})
    return urllib.request.build_opener(Redirects()).open(request, timeout=15)


def links(url):
    with fetch(url) as response:
        page = Links(response.geturl())
        for header in response.headers.get_all("Link", []):
            for link in re.split(r",(?=\s*<)", header):
                parts = link.split(";")
                if any(p.strip().lower() in ('rel="webmention"', 'rel=webmention') for p in parts[1:]):
                    page.endpoint = urllib.parse.urljoin(page.url, parts[0].strip().strip("<>"))
                    break
        page.feed(response.read(2_000_000).decode("utf-8", "replace"))
        return page


def selected():
    result = {}
    for item in collect_content({"blog", "microposts"}):
        fm = item.front_matter
        if item.draft or (fm.get("auto_translated") and (fm.get("interaction") or fm.get("webmention_targets"))):
            continue
        targets = set(fm.get("webmention_targets") or [])
        if fm.get("notify_target") and fm.get("interaction_url"):
            targets.add(fm["interaction_url"])
        if fm.get("federate"):
            targets.add(BRIDGY)
        if targets:
            digest = hashlib.sha256(item.path.read_bytes()).hexdigest()
            result[item.permalink] = {url: digest for url in sorted(targets)}
    return result


def send(source, target, removed):
    if not source.startswith(BASE_URL):
        raise ValueError("Unexpected source domain")
    try:
        page = links(source)
        linked = target in page.targets
    except urllib.error.HTTPError as error:
        if error.code not in (404, 410):
            raise
        linked = False
    if linked == removed:
        raise ValueError("Public page has not caught up with the deployment")
    endpoint = "https://fed.brid.gy/webmention" if target == BRIDGY else links(target).endpoint
    if not endpoint:
        return False
    payload = urllib.parse.urlencode({"source": source, "target": target}).encode()
    with fetch(endpoint, payload) as response:
        return 200 <= response.status < 300


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    current = selected()
    if args.baseline:
        if STATE.exists():
            raise ValueError("Existing state")
        STATE.write_text(json.dumps(current, indent=2) + "\n")
        return
    previous = json.loads(STATE.read_text())
    failed = False
    for source in sorted(previous.keys() | current.keys()):
        old = previous.get(source, {})
        new = current.get(source, {})
        for target in sorted(old.keys() | new.keys()):
            if old.get(target) == new.get(target):
                continue
            try:
                delivered = send(source, target, target not in new)
                if target not in new:
                    old.pop(target)
                elif delivered:
                    old[target] = new[target]
                else:
                    print("No Webmention endpoint for", urllib.parse.urlsplit(target).hostname)
                if old:
                    previous[source] = old
                else:
                    previous.pop(source, None)
                STATE.write_text(json.dumps(previous, indent=2) + "\n")
            except (OSError, ValueError) as error:
                print("Webmention failed for", source, type(error).__name__)
                failed = True
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
