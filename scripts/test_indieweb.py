import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import indieweb
import social_collect_comments as comments
import social_publish as social
import translate_pt_to_en as translate
from site_content import ContentItem


class IndieWebTests(unittest.TestCase):
    def test_only_explicit_links_and_one_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "note.md"
            path.write_text("note")
            post = ContentItem(path, "pt-BR", "microposts", "note", "https://degeferreira.me/note/", {
                "interaction": "reply", "interaction_url": "https://example.org/reply",
                "notify_target": True, "webmention_targets": ["https://example.org/marked"],
            }, "https://example.org/ordinary")
            translated = translate.build_front_matter(post, {"title": "", "description": "", "body": "note"})
            self.assertFalse(translated["federate"])
            self.assertFalse(translated["syndicate_bluesky"])
            other = ContentItem(path, "en", "microposts", "note", "https://degeferreira.me/en/note/", translated, "note")
            with patch.object(indieweb, "collect_content", return_value=[post, other]):
                result = indieweb.selected()
            self.assertEqual(list(result), [post.permalink])
            self.assertEqual(set(result[post.permalink]), {"https://example.org/reply", "https://example.org/marked"})

    def test_delivery_retries_and_removal(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state.json"
            state.write_text("{}")
            source = "https://degeferreira.me/post/"
            target = "https://example.org/"
            with patch.object(indieweb, "STATE", state), patch.object(indieweb, "selected", return_value={source: {target: "v1"}}) as selected, patch.object(indieweb, "send", return_value=True) as send, patch("sys.argv", ["indieweb.py"]):
                indieweb.main()
                indieweb.main()
                send.assert_called_once_with(source, target, False)
                selected.return_value = {}
                indieweb.main()
                send.assert_called_with(source, target, True)
                self.assertEqual(json.loads(state.read_text()), {})

    def test_native_like_resolves_syndicated_original(self):
        url = "https://degeferreira.me/blog/original/"
        post = ContentItem(Path("note.md"), "pt-BR", "microposts", "note", "https://degeferreira.me/note/", {
            "interaction": "like", "interaction_url": url,
        }, "")
        state = {"original": {"permalink": url, "targets": {"mastodon": {"url": "https://example.org/@author/123"}}}}
        with patch.dict("os.environ", {"MASTODON_INSTANCE": "https://example.org"}), patch.object(social, "request_form", return_value=({"id": "123"}, {})) as request:
            result = social.native_interaction("mastodon", post, state)
            self.assertEqual(result["action"], "like")
            self.assertEqual(request.call_args.args[0], "https://example.org/api/v1/statuses/123/favourite")
            self.assertIsNone(social.native_interaction("bluesky", post, state))

    def test_moderation_preserves_decision_but_rechecks_edits(self):
        queue = {}
        reply = {"url": "https://example.org/post", "text": "Hello", "source": "webmention"}
        comments.queue_reply(queue, "https://degeferreira.me/post/", reply)
        entry = next(iter(queue.values()))
        self.assertEqual(entry["status"], "pending")
        entry["status"] = "approved"
        comments.queue_reply(queue, "https://degeferreira.me/post/", reply)
        self.assertEqual(next(iter(queue.values()))["status"], "approved")
        comments.queue_reply(queue, "https://degeferreira.me/post/", {**reply, "text": "Changed"})
        self.assertEqual(next(iter(queue.values()))["status"], "pending")
