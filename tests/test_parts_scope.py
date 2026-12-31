"""Production filenames can contain the same letters as test and spec."""

import pytest
from conftest import corpus_repo

from vibexray.parts import build_parts
from vibexray.walker import collect_files


@pytest.mark.corpus
def test_parts_keep_production_specialty_files_and_skip_their_tests():
    files = collect_files(corpus_repo("RTE404__Doctor-Appointment-Agent"))
    paths = {part.file for part in build_parts(files, [])}

    assert {
        "src/config/specialties.ts",
        "tools/seed/specialty-corpus.ts",
        "tools/seed/specialty-resolver.ts",
        "tools/seed/verify-specialty-corpus.ts",
    } <= paths
    assert "src/config/specialties.test.ts" not in paths
    assert "tools/seed/specialty-corpus.test.ts" not in paths
