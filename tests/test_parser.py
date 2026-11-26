from ingestion.parser import CodeParser

def test_parser_reports_supported_grammar_availability():
    parser = CodeParser()
    assert isinstance(parser.is_supported("python"), bool)
    if not parser.is_supported("python"):
        import pytest
        with pytest.raises(ValueError, match="No Tree-sitter grammar"):
            parser.parse("print('hi')", "python")
