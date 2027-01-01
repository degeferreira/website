#!/usr/bin/env python3
"""Collect public replies from syndicated Mastodon and Bluesky posts."""

from __future__ import annotations

import argparse
import json
import hashlib
from pathlib import Path
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from site_content import ROOT, clean_markdown, collect_content
from social_publish import STATE_PATH, load_state, save_state


TAG_RE = re.compile(r"<[^>]+>")


def get_json(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    req = urllib.request.Request(url)
    for key, value in (headers or {}).items():
        req.add_header(key, value)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def safe_collect(label: str, callback: Any, previous: list[dict[str, str]]) -> list[dict[str, str]]:
    try:
        return callback()
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Skipping {label} replies: {exc}")
        return previous


def html_to_text(html: str) -> str:
    return clean_markdown(TAG_RE.sub(" ", html))


def mastodon_replies(target: dict[str, str]) -> list[dict[str, str]]:
    instance = os.environ.get("MASTODON_INSTANCE", "").strip().rstrip("/")
    token = os.environ.get("MASTODON_ACCESS_TOKEN", "").strip()
    status_id = target.get("id")
    if not instance or not token or not status_id:
        raise urllib.error.URLError("Mastodon configuration or post ID missing")
    data = get_json(f"{instance}/api/v1/statuses/{status_id}/context", {"Authorization": f"Bearer {token}"})
    replies: list[dict[str, str]] = []
    for item in data.get("descendants", []):
        account = item.get("account") or {}
        replies.append(
            {
                "source": "mastodon",
                "author": account.get("display_name") or account.get("acct") or "Mastodon user",
                "url": item.get("url") or item.get("uri") or "",
                "published": item.get("created_at") or "",
                "text": html_to_text(item.get("content") or ""),
            }
        )
    return replies


def bluesky_replies(target: dict[str, str]) -> list[dict[str, str]]:
    uri = target.get("uri", "").strip()
    if not uri.startswith("at://"):
        url = urllib.parse.urlsplit(target.get("url", ""))
        match = re.fullmatch(r"/profile/([^/]+)/post/([^/]+)/?", url.path)
        if url.scheme == "https" and url.hostname == "bsky.app" and match:
            actor, record_key = match.groups()
            uri = f"at://{actor}/app.bsky.feed.post/{record_key}"
    if not uri.startswith("at://"):
        raise urllib.error.URLError("Bluesky post AT URI missing or invalid")
    params = urllib.parse.urlencode({"uri": uri, "depth": "2"})
    data = get_json(f"https://public.api.bsky.app/xrpc/app.bsky.feed.getPostThread?{params}")
    replies: list[dict[str, str]] = []
    for reply in (data.get("thread") or {}).get("replies") or []:
        post = reply.get("post") or {}
        record = post.get("record") or {}
        author = post.get("author") or {}
        handle = author.get("handle") or "Bluesky user"
        rkey = (post.get("uri") or "").rsplit("/", 1)[-1]
        replies.append(
            {
                "source": "bluesky",
                "author": author.get("displayName") or handle,
                "url": f"https://bsky.app/profile/{handle}/post/{rkey}" if rkey else "",
                "published": record.get("createdAt") or "",
                "text": record.get("text") or "",
            }
        )
    return replies


def dedupe(items: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[str] = set()
    result: list[dict[str, str]] = []
    for item in sorted(items, key=lambda entry: entry.get("published", "")):
        key = item.get("url") or json.dumps(item, sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        result.append(item)
    return result


def threads_replies(target: dict[str, str]) -> list[dict[str, str]]:
    token = os.environ.get("THREADS_ACCESS_TOKEN", "").strip()
    post_id = target.get("id")
    if not token or not post_id:
        raise urllib.error.URLError("Threads token or post ID missing")
    query = urllib.parse.urlencode({"fields": "id,text,username,permalink,timestamp", "limit": "100"})
    data = get_json(f"https://graph.threads.net/v1.0/{post_id}/conversation?{query}", {"Authorization": f"Bearer {token}"})
    return [{"source": "threads", "author": item.get("username") or "Threads user", "url": item.get("permalink") or "", "published": item.get("timestamp") or "", "text": item.get("text") or ""} for item in data.get("data", [])]


def webmention_replies(target: str) -> list[dict[str, str]]:
    replies = []
    page = 0
    while True:
        query = urllib.parse.urlencode({"target": target, "per-page": 100, "page": page})
        result = get_json(f"https://webmention.io/api/mentions.jf2?{query}")
        for item in result.get("children", []):
            if item.get("wm-private") or item.get("wm-target") != target or item.get("wm-property") in {"like-of", "repost-of"}:
                continue
            body = (item.get("content") or {}).get("text")
            if body:
                replies.append({
                    "source": "webmention",
                    "author": (item.get("author") or {}).get("name") or "Visitante",
                    "text": body,
                    "url": item.get("wm-source", ""),
                    "published": item.get("published", ""),
                })
        page += 1
        if page >= result.get("paging", {}).get("total-pages", 1):
            return replies


def queue_reply(queue: dict, target: str, reply: dict) -> None:
    url = reply.get("url", "")
    if urllib.parse.urlsplit(url).scheme not in {"https", "http"} or not reply.get("text"):
        return
    identity = hashlib.sha256(f"{target}\n{url}".encode()).hexdigest()
    previous = queue.get(identity, {})
    if previous.get("text") == reply["text"]:
        return
    queue[identity] = {**reply, "target": target, "status": "pending"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--queue", type=Path, required=True)
    args = parser.parse_args()
    queue = json.loads(args.queue.read_text()) if args.queue.exists() else {}
    state = load_state()
    posts = {p.permalink for p in collect_content({"blog", "microposts", "photos"}) if not p.draft}
    for record in state.values():
        target = record["permalink"]
        if target not in posts:
            continue
        for source, collect in (
            ("mastodon", mastodon_replies),
            ("bluesky", bluesky_replies),
            ("threads", threads_replies),
        ):
            if external := record.get("targets", {}).get(source):
                if external.get("action"):
                    continue
                for reply in safe_collect(source, lambda: collect(external), []):
                    queue_reply(queue, target, reply)
        record.pop("comments", None)
        record.pop("comments_collected_at", None)

    for target in sorted(posts):
        for reply in safe_collect("Webmention", lambda: webmention_replies(target), []):
            queue_reply(queue, target, reply)

    approved = {}
    for item in queue.values():
        if item["status"] == "approved" and item["target"] in posts:
            approved.setdefault(item["target"], []).append({
                field: item[field] for field in ("author", "url", "text")
            })
    if not args.dry_run:
        args.queue.write_text(json.dumps(queue, indent=2, ensure_ascii=False) + "\n")
        (ROOT / "data/social/approved.json").write_text(json.dumps(approved, indent=2, ensure_ascii=False) + "\n")
        save_state(state)


if __name__ == "__main__":
    main()
