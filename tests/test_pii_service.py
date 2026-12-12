
import pytest

from app.security.pii_service import PIIService


@pytest.fixture
def pii():
    return PIIService()


@pytest.mark.parametrize(
    "text, expected",
    [
        (
            "My email is john@example.com",
            "My email is <EMAIL_ADDRESS>"
        ),
        (
            "My phone is 01012345678",
            "My phone is <PHONE_NUMBER>"
        ),
        (
            "رقم تليفوني ٠١٠١٢٣٤٥٦٧٨",
            "رقم تليفوني <PHONE_NUMBER>"
        ),
        (
            "Phone: ۰۱۰۱۲۳۴۵۶۷۸",
            "Phone: <PHONE_NUMBER>"
        ),
        (
            "اسمي أحمد محمد",
            "اسمي <PERSON>"
        ),
        (
            "أنا محمد علي والبريد الإلكتروني ahmed@example.com",
            "أنا <PERSON> <EMAIL_ADDRESS>"
        ),
        (
            "الطلب وصل متأخر والمنتج فيه مشكلة",
            "الطلب وصل متأخر والمنتج فيه مشكلة"
        ),
        (
            "عايز أستفسر عن حالة الطلب رقم 12345",
            "عايز أستفسر عن حالة الطلب رقم 12345"
        ),
        (
            "",
            ""
        ),
        (
            "   ",
            "   "
        ),
    ]
)
def test_detect_and_redact(pii, text, expected):
    result = pii.detect_and_redact(text)

    assert result["redacted_text"] == expected


def test_invalid_input(pii):
    with pytest.raises(
        TypeError,
        match="Input text must be a string"
    ):
        pii.detect_and_redact(123)


def test_detected_entities_structure(pii):
    result = pii.detect_and_redact(
        "My email is john@example.com"
    )

    assert len(result["detected_entities"]) == 1
    assert result["detected_entities"][0]["entity_type"] == "EMAIL_ADDRESS"
    assert result["detected_entities"][0]["score"] >= 0.70
