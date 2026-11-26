from ingestion.extractor import CodeExtractor

class Node:
    def __init__(self, kind, start, end, children=None, fields=None, row=0, end_row=0):
        self.type=kind; self.start_byte=start; self.end_byte=end
        self.children=children or []; self.fields=fields or {}
        self.start_point=(row,0); self.end_point=(end_row,0); self.parent=None
        for child in self.children: child.parent=self
    def child_by_field_name(self, name): return self.fields.get(name)

class Tree:
    def __init__(self, root): self.root_node=root

def test_extractor_tracks_class_and_method_hierarchy():
    source='class Service:\n    def login(self):\n        return True\n'
    method_name=Node('identifier', source.index('login'), source.index('login') + len('login'))
    method_name.text=b'login'
    method=Node('function_definition', source.index('    def'), len(source.encode()), fields={'name': method_name}, row=1, end_row=2)
    cls_name=Node('identifier', 6, 13)
    cls_name.text=b'Service'
    cls=Node('class_definition', 0, len(source.encode()), children=[method], fields={'name': cls_name}, row=0, end_row=2)
    root=Node('module', 0, len(source.encode()), children=[cls], row=0, end_row=2)
    result=CodeExtractor().extract(Tree(root), source, 'python')
    assert [(x['type'],x['name'],x['parent']) for x in result] == [('class','Service',None),('method','login','Service')]
