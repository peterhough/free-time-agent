"""Unit tests for the search/source-quality helpers in agent.py.

Run with: python -m unittest test_agent
No network or API key needed: the Gemini client import is stubbed and
search/fetch are monkeypatched where used.
"""
import sys
import types
import unittest
from unittest import mock

# agent.py imports google.genai at module level; stub it for tests.
google = types.ModuleType("google")
genai = types.ModuleType("google.genai")
genai.errors = types.SimpleNamespace(APIError=Exception)
genai.types = types.SimpleNamespace()
google.genai = genai
sys.modules.setdefault("google", google)
sys.modules.setdefault("google.genai", genai)

import agent  # noqa: E402


class CleanUrlTests(unittest.TestCase):
    def test_unwraps_duckduckgo_redirect(self):
        url = ("https://duckduckgo.com/l/?uddg="
               "https%3A%2F%2Fwww.epa.gov%2Fpfas%3Futm_source%3Dx&rut=abc")
        self.assertEqual(agent.clean_url(url), "https://www.epa.gov/pfas")

    def test_rejects_relative_redirect(self):
        self.assertEqual(agent.clean_url("/go/v1/AXupCvyXhvI0azKyKAGaI7KHlVNhW"), "")

    def test_strips_tracking_and_fragment(self):
        self.assertEqual(
            agent.clean_url("https://example.org/a?id=3&utm_medium=x#top"),
            "https://example.org/a?id=3")

    def test_rejects_non_http(self):
        self.assertEqual(agent.clean_url("javascript:alert(1)"), "")


class RankTests(unittest.TestCase):
    def test_primary_source_beats_wikipedia_and_domains_are_capped(self):
        results = [
            {"title": "PFAS drinking water", "url": "https://en.wikipedia.org/wiki/PFAS",
             "snippet": "PFAS in drinking water overview " * 4},
            {"title": "PFAS drinking water limits",
             "url": "https://www.epa.gov/pfas/limits",
             "snippet": "Official PFAS drinking water limits and guidance " * 4},
            {"title": "PFAS drinking water", "url": "https://example.com/a",
             "snippet": "x"},
            {"title": "PFAS drinking water", "url": "https://example.com/b",
             "snippet": "x"},
            {"title": "PFAS drinking water", "url": "https://example.com/c",
             "snippet": "x"},
        ]
        picked = agent.rank_results("PFAS drinking water limits", results, set())
        self.assertEqual(picked[0]["domain"], "epa.gov")
        self.assertLessEqual(
            sum(r["domain"] == "example.com" for r in picked), 2)


class GatherTests(unittest.TestCase):
    def test_fetches_next_candidate_when_first_page_is_thin(self):
        search_results = [
            {"title": "Thin", "url": "https://www.gov.uk/thin",
             "snippet": "indoor air guidance " * 5},
            {"title": "Useful", "url": "https://example.com/indoor-air",
             "snippet": "indoor air guidance " * 5},
        ]

        def fake_fetch(url):
            if url.endswith("/thin"):
                return "too short", url
            return "useful page text " * 80, url

        with mock.patch.object(agent, "web_search", return_value=search_results), \
                mock.patch.object(agent, "fetch_page", side_effect=fake_fetch):
            text, sources, quality = agent.gather(["indoor air guidance"])

        self.assertIn("useful page text", text)
        self.assertEqual(quality["primary"], 1)
        self.assertEqual(quality["pages"], 1)
        self.assertTrue(all(s["url"].startswith("https://")
                            for s in sources.values()))


class WebSearchTests(unittest.TestCase):
    def test_simplified_query_retry_when_nothing_found(self):
        calls = []

        def fake_ddg(query, n=8, region="", backend=""):
            calls.append((query, region, backend))
            if query == "NSF ANSI PFAS certification":
                return [{"title": "NSF", "url": "https://www.nsf.org/pfas",
                         "snippet": "certification"}]
            raise Exception("No results found.")

        with mock.patch.object(agent, "ddg_search", side_effect=fake_ddg), \
                mock.patch.object(agent, "wiki_search", return_value=[]):
            results = agent.web_search(
                "NSF ANSI 53 58 PFAS certification levels")

        self.assertEqual(len(results), 1)
        # Neutral attempt first, then the labelled fallback region.
        self.assertEqual(calls[0][1:], ("wt-wt", "duckduckgo"))
        self.assertEqual(calls[1][1], "us-en")

    def test_thin_neutral_results_are_topped_up(self):
        def fake_ddg(query, n=8, region="", backend=""):
            if backend == "duckduckgo":
                return [{"title": "One", "url": "https://example.org/one",
                         "snippet": "x"}]
            return [{"title": str(i), "url": f"https://example.com/{i}",
                     "snippet": "x"} for i in range(5)]

        with mock.patch.object(agent, "ddg_search", side_effect=fake_ddg):
            results = agent.web_search("indoor air guidance")
        self.assertEqual(len(results), 6)


class CitationTests(unittest.TestCase):
    def test_expands_known_and_drops_unknown(self):
        sources = {"S1": {"title": "EPA", "url": "https://www.epa.gov/pfas",
                          "domain": "epa.gov"}}
        out = agent.expand_citations(
            "Limit [S1], guess [S9], junk [x](/go/v1/abc).", sources)
        self.assertIn("([epa.gov](https://www.epa.gov/pfas))", out)
        self.assertNotIn("S9", out)
        self.assertNotIn("/go/v1/", out)


class KnowledgeOpsTests(unittest.TestCase):
    OLD = ("### Topics I've Covered\n- Nature: slime mold.\n\n"
           "### Practical & Useful Research\n- **PFAS:** limits ([epa.gov](https://www.epa.gov/pfas)).\n"
           "- *Open:* NSF criteria.\n\n"
           "### Earlier Curiosities\n- Pigments: cochineal.\n")

    def test_append_and_replace_preserve_untouched_text(self):
        ops = [
            {"op": "append", "section": "### Practical & Useful Research",
             "text": "- **Credit freezes:** free at all three bureaus."},
            {"op": "replace", "find": "- *Open:* NSF criteria.",
             "text": "- *Open:* NSF criteria; private-well testing."},
        ]
        new, applied, errors = agent.apply_knowledge_ops(self.OLD.strip(), ops)
        self.assertEqual((applied, errors), (2, []))
        self.assertIn("- **Credit freezes:**", new)
        # Append lands inside its section, before the next heading.
        self.assertLess(new.index("Credit freezes"),
                        new.index("### Earlier Curiosities"))
        # Untouched sections are byte-for-byte identical.
        self.assertIn("### Earlier Curiosities\n- Pigments: cochineal.", new)
        self.assertIn("([epa.gov](https://www.epa.gov/pfas))", new)

    def test_ambiguous_or_missing_anchor_rejects_whole_batch(self):
        ops = [{"op": "append", "section": "### Practical & Useful Research",
                "text": "- New."},
               {"op": "remove", "find": "not in the file"}]
        new, applied, errors = agent.apply_knowledge_ops(self.OLD.strip(), ops)
        self.assertEqual(applied, 0)
        self.assertTrue(errors)
        self.assertEqual(new, self.OLD.strip())

    def test_budgets_and_parse(self):
        ops = [{"op": "append", "section": "### Practical & Useful Research",
                "text": "x" * (agent.MAX_KNOWLEDGE_ADDED + 1)}]
        _, applied, errors = agent.apply_knowledge_ops(self.OLD.strip(), ops)
        self.assertEqual(applied, 0)
        self.assertTrue(any("budget" in e for e in errors))
        self.assertEqual(agent.parse_knowledge_ops("[]"), [])
        self.assertEqual(
            agent.parse_knowledge_ops('```json\n[{"op": "none"}]\n```'),
            [{"op": "none"}])
        self.assertIsNone(agent.parse_knowledge_ops("not json"))


if __name__ == "__main__":
    unittest.main()
