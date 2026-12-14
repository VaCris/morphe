import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'atlas'))
from typography_lab import specimen, FAMILIES, COPY

class TypeTests(unittest.TestCase):
    def test_all_families_same_copy(self):
        for family in FAMILIES:
            source=specimen(family,COPY)
            for text in COPY: self.assertIn(text,source)
            self.assertIn(f'font-family:"{family}",Arial,sans-serif',source)
            self.assertIn('font-weight:700',source)
    def test_copy_is_escaped(self):
        self.assertIn('&lt;script&gt;',specimen('Inter',['<script>','Heading','Body']))
    def test_font_css_injection_rejected(self):
        with self.assertRaises(ValueError): specimen('Inter; color:red',COPY)
    def test_real_family_name(self):
        self.assertIn('Noto Sans Display Condensed',specimen('Noto Sans Display Condensed',COPY))

if __name__=='__main__': unittest.main()
