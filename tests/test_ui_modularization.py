from importlib import import_module
from pathlib import Path


def test_legacy_workbench_pages_are_separate_modules():
    for page in ('dashboard', 'index', 'ask', 'history', 'settings', 'about'):
        module = import_module(f'ui.pages.{page}')
        assert callable(module.render)
    assert Path('ui/styles/theme.css').is_file()


def test_app_routes_to_all_modular_and_advanced_pages():
    source = Path('ui/app.py').read_text(encoding='utf-8')
    for page in ('Dashboard', 'Index', 'Ask', 'History', 'Settings', 'About',
                 'Code Explorer', 'Architecture', 'Code Review', 'Jobs'):
        assert f"page == '{page}'" in source
