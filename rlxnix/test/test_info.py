import json
from pathlib import Path

from rlxnix import info


def test_metadata_constants_match_info_json():
    metadata_file = Path(info.__file__).with_name("info.json")
    with metadata_file.open(encoding="utf-8") as file:
        metadata = json.load(file)

    fields = (
        "NAME",
        "VERSION",
        "STATUS",
        "RELEASE",
        "AUTHOR",
        "COPYRIGHT",
        "CONTACT",
        "BRIEF",
        "HOMEPAGE",
    )
    for field in fields:
        assert getattr(info, field) == metadata[field]
