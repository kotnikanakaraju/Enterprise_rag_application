import sys
import os

# Each FastAPI microservice has its own local `app` package. Since they share
# the same module name, drop any previously-cached `app*` modules (e.g. from
# test_chunking_service.py) before importing this service's version.
for mod in list(sys.modules):
    if mod == "app" or mod.startswith("app."):
        del sys.modules[mod]

service_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../services/ingestion-service"))
sys.path.insert(0, service_path)
from app.parser import extract_text  # noqa: E402


def test_extract_text_txt(tmp_path):
    f = tmp_path / "sample.txt"
    f.write_text("hello enterprise rag")
    assert extract_text(str(f)) == "hello enterprise rag"


def test_extract_text_unsupported(tmp_path):
    f = tmp_path / "sample.xyz"
    f.write_text("data")
    try:
        extract_text(str(f))
        assert False, "should have raised"
    except ValueError:
        pass
