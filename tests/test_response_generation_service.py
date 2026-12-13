from types import SimpleNamespace

from app.services.response_generation_service import (
    ResponseGenerationService,
)


class FakeLLM:
    def __init__(self, responses):
        self.responses = responses
        self.calls = 0
        self.messages = []

    def invoke(self, messages):
        self.messages.append(messages)
        response = self.responses[self.calls]
        self.calls += 1
        return response


class FakeProvider:
    def __init__(self, llm):
        self.llm = llm

    def get_llm(self):
        return self.llm


def make_response(content):
    return SimpleNamespace(
        content=content,
        response_metadata={},
        additional_kwargs={},
        usage_metadata=None,
    )


def test_generate_response_retries_when_citation_coverage_fails():
    llm = FakeLLM([
        make_response("A factual claim without a citation."),
        make_response("A factual claim. [Source 1]"),
    ])
    service = ResponseGenerationService(FakeProvider(llm))

    answer = service.generate_response(
        question="login issue",
        context="The support guide provides a troubleshooting step.",
        sources=[{
            "source_id": 1,
            "source": "guide.pdf",
            "page_number": 2,
        }],
    )

    assert llm.calls == 2
    assert "[Source: guide.pdf, Page: 2]" in answer


def test_retry_includes_uncited_content_and_accepts_neutral_closing():
    llm = FakeLLM([
        make_response(
            "This is a common issue.\n\n"
            "- Check your internet connection. [Source 1]\n\n"
            "If the issue continues, we will investigate it."
        ),
        make_response(
            "- Check your internet connection. [Source 1]\n\n"
            "Thank you for reaching out, and we're here to help!"
        ),
    ])
    service = ResponseGenerationService(FakeProvider(llm))

    answer = service.generate_response(
        question="login issue",
        context="Check the internet connection.",
        sources=[{
            "source_id": 1,
            "source": "guide.pdf",
            "page_number": 2,
        }],
    )

    retry_prompt = llm.messages[1][1].content
    assert "This is a common issue." in retry_prompt
    assert "we will investigate it" in retry_prompt
    assert llm.calls == 2
    assert "Thank you for reaching out" in answer


def test_repeated_uncited_paragraphs_are_removed_after_retry():
    response = (
        "Hi there,\n\n"
        "It looks like this is a common technical issue.\n\n"
        "- Check your internet connection. [Source 1]\n\n"
        "If the issue continues, we will investigate it."
    )
    llm = FakeLLM([
        make_response(response),
        make_response(response),
    ])
    service = ResponseGenerationService(FakeProvider(llm))

    answer = service.generate_response(
        question="login issue",
        context="Check the internet connection.",
        sources=[{
            "source_id": 1,
            "source": "guide.pdf",
            "page_number": 2,
        }],
    )

    assert llm.calls == 2
    assert "- Check your internet connection." in answer
    assert "common technical issue" not in answer
    assert "we will investigate it" not in answer


def test_neutral_thank_you_closing_does_not_need_citation():
    service = ResponseGenerationService(FakeProvider(FakeLLM([])))

    closings = [
        "If you have any other questions, feel free to let us know.",
        "If you have any further questions or need assistance "
        "with the cancellation, let us know!",
        "Thank you for reaching out, and let us know if you need "
        "further assistance.",
        "Thank you for reaching out, and we're here to help!",
    ]

    for closing in closings:
        service.validate_citation_coverage(closing)


def test_cited_answer_with_neutral_closing_passes_coverage():
    service = ResponseGenerationService(FakeProvider(FakeLLM([])))

    service.validate_citation_coverage(
        "Kemet Credit is valid for 24 months. "
        "[Source: policy.pdf, Page: 2]\n\n"
        "If you have any other questions, feel free to let us know."
    )


def test_realistic_kemet_credit_answer_retries_and_passes():
    sources = [
        {
            "source_id": source_id,
            "source": f"policy-{source_id}.pdf",
            "page_number": 2,
        }
        for source_id in range(1, 6)
    ]
    llm = FakeLLM([
        make_response(
            "Hello!\n"
            "The Kemet Credit in your account is valid for:\n\n"
            "- Refund-issued Kemet Credit: 24 months. [Source 1]\n"
            "- Promotional Kemet Credit: 90 days. [Source 5]\n\n"
            "If you have any other questions, feel free to let us know."
        ),
        make_response(
            "Hello! The Kemet Credit in your account is valid for "
            "24 months. [Source 1] [Source 2] [Source 3] "
            "[Source 4] [Source 5]\n\n"
            "If you have any other questions, feel free to let us know."
        ),
    ])
    service = ResponseGenerationService(FakeProvider(llm))

    answer = service.generate_response(
        question="How long is Kemet Credit valid?",
        context="Refund credit is valid for 24 months.",
        sources=sources,
    )

    assert llm.calls == 2
    assert "[Source: policy-1.pdf, Page: 2]" in answer
