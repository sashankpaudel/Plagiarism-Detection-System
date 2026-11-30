from django.shortcuts import redirect, render

from plagiarismchecker.algorithm import fileSimilarity, main
from plagiarismchecker.algorithm.webSearch import SearchNotConfigured
from plagiarismchecker.text_extraction import UnsupportedFileType, extract_text

HOME_TEMPLATE = "pc/index.html"
COMPARE_TEMPLATE = "pc/doc_compare.html"


def home(request):
    return render(request, HOME_TEMPLATE)


def fileCompare(request):
    return render(request, COMPARE_TEMPLATE)


def _web_search_response(request, text):
    if not text.strip():
        return render(request, HOME_TEMPLATE, {"error": "Please enter some text to check."})
    try:
        percent, link = main.findSimilarity(text)
    except SearchNotConfigured as exc:
        return render(request, HOME_TEMPLATE, {"error": str(exc)})
    return render(request, HOME_TEMPLATE, {"link": link, "percent": round(percent, 2)})


def test(request):
    """Web search for pasted text."""
    if request.method != "POST":
        return redirect("plagiarism-check-mainpage")
    return _web_search_response(request, request.POST.get("q", ""))


def filetest(request):
    """Web search for an uploaded .txt, .docx or .pdf file."""
    if request.method != "POST" or "docfile" not in request.FILES:
        return redirect("plagiarism-check-mainpage")
    try:
        text = extract_text(request.FILES["docfile"])
    except UnsupportedFileType as exc:
        return render(request, HOME_TEMPLATE, {"error": str(exc)})
    return _web_search_response(request, text)


def _compare_response(request, text1, text2):
    if not text1.strip() or not text2.strip():
        error = "Both documents need some text to compare."
        return render(request, COMPARE_TEMPLATE, {"error": error})
    result = fileSimilarity.findFileSimilarity(text1, text2)
    return render(request, COMPARE_TEMPLATE, {"result": round(result, 2)})


def twofiletest1(request):
    """Compare two pasted texts."""
    if request.method != "POST":
        return redirect("compare")
    return _compare_response(request, request.POST.get("q1", ""), request.POST.get("q2", ""))


def twofilecompare1(request):
    """Compare two uploaded files (.txt, .docx or .pdf, can be mixed)."""
    if request.method != "POST" or not {"docfile1", "docfile2"} <= request.FILES.keys():
        return redirect("compare")
    try:
        text1 = extract_text(request.FILES["docfile1"])
        text2 = extract_text(request.FILES["docfile2"])
    except UnsupportedFileType as exc:
        return render(request, COMPARE_TEMPLATE, {"error": str(exc)})
    return _compare_response(request, text1, text2)
