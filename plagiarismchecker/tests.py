import io
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings
from docx import Document

from plagiarismchecker.algorithm import ConsineSim, fileSimilarity, main, webSearch
from plagiarismchecker.text_extraction import UnsupportedFileType, extract_text


class FileSimilarityTests(SimpleTestCase):
    def test_identical_texts_are_100_percent(self):
        text = "The quick brown fox jumps over the lazy dog"
        self.assertAlmostEqual(fileSimilarity.findFileSimilarity(text, text), 100.0)

    def test_unrelated_texts_are_0_percent(self):
        score = fileSimilarity.findFileSimilarity(
            "apples bananas cherries", "rockets planets galaxies"
        )
        self.assertEqual(score, 0.0)

    def test_stop_words_only_does_not_divide_by_zero(self):
        self.assertEqual(fileSimilarity.findFileSimilarity("the and of", "a an the"), 0.0)

    def test_case_and_punctuation_are_ignored(self):
        score = fileSimilarity.findFileSimilarity("Machine Learning!", "machine learning")
        self.assertAlmostEqual(score, 100.0)


class CosineSimTests(SimpleTestCase):
    def test_empty_text_scores_zero(self):
        self.assertEqual(ConsineSim.cosineSim("", "anything"), 0.0)

    def test_identical_text_scores_one(self):
        self.assertAlmostEqual(ConsineSim.cosineSim("hello world", "hello world"), 1.0)


class GetQueriesTests(SimpleTestCase):
    def test_stop_words_are_removed(self):
        queries = main.getQueries("The cat sat on the mat with a very fluffy hat today.")
        words = [w.lower() for query in queries for w in query]
        self.assertNotIn("the", words)
        self.assertIn("cat", words)

    def test_consecutive_stop_words_are_all_removed(self):
        # The old implementation removed items while iterating and skipped some.
        queries = main.getQueries("cats and the dogs run fast over hills daily")
        words = [w.lower() for query in queries for w in query]
        self.assertNotIn("and", words)
        self.assertNotIn("the", words)

    def test_long_sentences_are_chunked(self):
        sentence = " ".join(f"word{i}" for i in range(20))
        queries = main.getQueries(sentence, n=9)
        self.assertTrue(all(len(q) <= 9 for q in queries))
        self.assertEqual(sum(len(q) for q in queries), 18)  # last 2-word chunk dropped

    def test_short_sentences_are_skipped(self):
        self.assertEqual(main.getQueries("Too short."), [])


class FakeSearchResource:
    def __init__(self, items):
        self.items = items

    def list(self, q, cx):
        return self

    def execute(self):
        return {"searchInformation": {"totalResults": str(len(self.items))}, "items": self.items}


@override_settings(GOOGLE_API_KEY="test-key", GOOGLE_CSE_ID="test-cx")
class WebSearchTests(SimpleTestCase):
    def test_best_matching_link_is_recorded(self):
        resource = FakeSearchResource(
            [
                {"link": "https://a.example", "snippet": "nothing in common"},
                {
                    "link": "https://b.example",
                    "snippet": "plagiarism detection with cosine similarity",
                },
            ]
        )
        output, c, errors = webSearch.searchWeb(
            "plagiarism detection cosine similarity", {}, {}, resource=resource
        )
        self.assertEqual(errors, 0)
        self.assertEqual(list(output), ["https://b.example"])
        self.assertGreater(c["https://b.example"], 0)

    def test_no_results_is_not_an_error(self):
        output, c, errors = webSearch.searchWeb("query", {}, {}, resource=FakeSearchResource([]))
        self.assertEqual((output, c, errors), ({}, {}, 0))

    @override_settings(GOOGLE_API_KEY="", GOOGLE_CSE_ID="")
    def test_missing_credentials_raise_clear_error(self):
        with self.assertRaises(webSearch.SearchNotConfigured):
            webSearch.searchWeb("query", {}, {})


class TextExtractionTests(SimpleTestCase):
    def test_txt_is_decoded_not_bytes_repr(self):
        upload = SimpleUploadedFile("doc.txt", "héllo world".encode())
        self.assertEqual(extract_text(upload), "héllo world")

    def test_docx_paragraphs_are_joined(self):
        document = Document()
        document.add_paragraph("first paragraph")
        document.add_paragraph("second paragraph")
        buffer = io.BytesIO()
        document.save(buffer)
        upload = SimpleUploadedFile("doc.docx", buffer.getvalue())
        self.assertEqual(extract_text(upload), "first paragraph\nsecond paragraph")

    def test_unsupported_extension_raises(self):
        with self.assertRaises(UnsupportedFileType):
            extract_text(SimpleUploadedFile("image.png", b"\x89PNG"))


class ViewTests(SimpleTestCase):
    def test_home_page_renders(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Plagiarism Checker")

    def test_compare_two_texts(self):
        response = self.client.post(
            "/twofiletest1/", {"q1": "data science rocks", "q2": "data science rocks"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["result"], 100.0)

    def test_compare_with_empty_text_shows_error(self):
        response = self.client.post("/twofiletest1/", {"q1": "", "q2": "something"})
        self.assertContains(response, "Both documents need some text")

    def test_compare_mixed_file_types(self):
        response = self.client.post(
            "/twofilecompare1/",
            {
                "docfile1": SimpleUploadedFile("a.txt", b"neural networks learn features"),
                "docfile2": SimpleUploadedFile("b.txt", b"neural networks learn features"),
            },
        )
        self.assertEqual(response.context["result"], 100.0)

    def test_get_on_post_endpoint_redirects(self):
        self.assertEqual(self.client.get("/test/").status_code, 302)

    @mock.patch(
        "plagiarismchecker.views.main.findSimilarity",
        return_value=(42.123, {"https://x.example": 42.1}),
    )
    def test_web_search_result_is_rounded(self, _find):
        response = self.client.post("/test/", {"q": "some text to check"})
        self.assertEqual(response.context["percent"], 42.12)

    @override_settings(GOOGLE_API_KEY="", GOOGLE_CSE_ID="")
    def test_web_search_without_credentials_shows_error(self):
        text = "Plagiarism detection systems compare submitted documents against web sources."
        response = self.client.post("/test/", {"q": text})
        self.assertContains(response, "GOOGLE_API_KEY")
