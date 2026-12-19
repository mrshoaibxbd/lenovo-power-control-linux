import xml.etree.ElementTree as ET
from pathlib import Path


def test_distribution_terms():
    text = Path("LICENSE").read_text()
    assert text.startswith("MIT License\n\nCopyright (c) 2026 Md Shoaib Mahmud\n\n")
    terms = Path("debian/copyright").read_text().split("\nLicense: Expat\n")[-1]
    assert (
        "\n".join(line[1:] if line != " ." else "" for line in terms.splitlines()) + "\n"
        == text.split("\n\n", 2)[-1]
    )
    app = ET.parse(next(Path("data").glob("*.metainfo.xml")))
    assert app.findtext("metadata_license") == "CC0-1.0"
    assert app.findtext("project_license") == "MIT"
