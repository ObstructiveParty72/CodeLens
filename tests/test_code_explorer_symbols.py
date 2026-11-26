from ui.services.code_symbols import _symbols


def test_python_ast_symbol_extraction():
    source = 'class User:\n    def login(self):\n        pass\n\ndef helper():\n    pass\n'
    found = _symbols(source, '.py')
    assert [(item['kind'], item['name']) for item in found] == [('class', 'User'), ('function', 'login'), ('function', 'helper')]
    assert next(item for item in found if item['name'] == 'login')['line'] == 2


def test_javascript_symbol_extraction():
    source = 'export class Client {}\nexport function connect() {}\nconst fetchData = async () => {}\n'
    found = _symbols(source, '.ts')
    names = {item['name'] for item in found}
    assert {'Client', 'connect', 'fetchData'} <= names
