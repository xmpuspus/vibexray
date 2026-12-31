import pytest
from conftest import corpus_repo
from rule_helpers import hit_with, run

from vibexray.rules.mock_data import bundled_records, mock_model
from vibexray.walker import SourceFile, collect_files

MILK = "milk-me-not/src/components/MapboxWorldMap.tsx"


def test_mock_array_ignores_real_database_tools():
    assert run("mock-array-literal", "ai-customer-support-agent/src/lib/agent/tools.ts") == []


def test_mock_library_import_flags_faker():
    found = hit_with("mock-library-import", "@faker-js/faker", "docs/faker-usage.js")
    assert found and found[0].label == "throwaway"


def test_mock_library_import_ignores_map_component():
    assert run("mock-library-import", MILK) == []


def test_mock_path_flags_the_file_that_imports_a_mock_module():
    found = run("mock-path-segment", "nexora-ai/lib/ai-mock.ts", "nexora-ai/lib/ai.ts")
    assert any(f.file == "lib/ai.ts" and f.related_file == "lib/ai-mock.ts" for f in found)


def test_mock_path_needs_an_importer():
    assert run("mock-path-segment", "nexora-ai/lib/ai-mock.ts") == []


def test_placeholder_identity_flags_example_email_in_store_data():
    assert hit_with("placeholder-identity", "example.com", "Snodrod__ai-support-agent/src/data.ts")


def test_placeholder_identity_ignores_map_component():
    assert run("placeholder-identity", MILK) == []


def test_rules_without_a_corpus_hit_stay_quiet_on_real_code():
    for rid in ("lorem-ipsum", "json-file-as-database", "inline-record-array"):
        assert run(rid, MILK) == [], rid


@pytest.mark.corpus
@pytest.mark.parametrize(
    ("repo", "expected"),
    [
        (
            "R3108__Customer_Support_Agent",
            {"backend/data/customers.json", "backend/data/orders.json"},
        ),
        ("harshadasari__ai-customer-support-agent", {"backend/data/seed/customers.json"}),
    ],
)
def test_bundled_records_reports_paths_without_record_values(repo, expected):
    found = bundled_records.run(collect_files(corpus_repo(repo)))
    assert {f.file for f in found} == expected
    assert all(f.line == 1 and f.snippet in {"[", "{"} for f in found)


@pytest.mark.corpus
@pytest.mark.parametrize(
    ("repo", "path", "evidence"),
    [
        ("ai-customer-support-agent", "src/lib/ai/index.ts", 'AI_PROVIDER || "mock"'),
        ("nexora-ai", "lib/ai-mock.ts", "MockLanguageModelV2"),
    ],
)
def test_mock_model_reports_a_simulated_provider(repo, path, evidence):
    root = corpus_repo(repo)
    [finding] = mock_model.run([SourceFile(path, (root / path).read_text(encoding="utf-8"))])
    assert finding.file == path and evidence in finding.snippet


@pytest.mark.corpus
def test_mock_model_does_not_flag_a_real_provider_default():
    root = corpus_repo("nexora-ai")
    path = "lib/env.ts"
    assert mock_model.run([SourceFile(path, (root / path).read_text(encoding="utf-8"))]) == []
