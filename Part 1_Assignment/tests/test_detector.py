#!/usr/bin/env python3
"""
Unit tests for the Code Smell Detector
"""

import unittest
import tempfile
import os
from code_smell_detector import CodeSmellDetector, load_config, generate_report


class TestCodeSmellDetector(unittest.TestCase):
    """Test cases for the Code Smell Detector"""
    
    def setUp(self):
        """Set up test configuration"""
        self.config = {
            'smells': {
                'long_method': True,
                'god_class': True,
                'duplicated_code': True,
                'large_parameter_list': True,
                'magic_numbers': True,
                'feature_envy': True
            },
            'thresholds': {
                'long_method_lines': 5,  # Lower threshold for testing
                'god_class_methods': 3,
                'god_class_attributes': 3,
                'large_parameter_list': 3,
                'duplicated_code_min_lines': 2,
                'feature_envy_ratio': 0.5
            }
        }
    
    def test_long_method_detection(self):
        """Test detection of long methods"""
        code = '''
def short_method():
    return 1

def long_method():
    # This is a long method
    x = 1
    y = 2
    z = 3
    a = 4
    b = 5
    c = 6
    return x + y + z + a + b + c
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            temp_file = f.name
        
        try:
            detector = CodeSmellDetector(self.config)
            detections = detector.detect_smells(temp_file)
            
            # Should detect long_method but not short_method
            long_method_detections = [d for d in detections if d.smell_type == 'Long Method']
            self.assertEqual(len(long_method_detections), 1)
            self.assertIn("Method 'long_method' has", long_method_detections[0].description)
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_god_class_detection(self):
        """Test detection of god classes"""
        code = '''
class SmallClass:
    def method1(self):
        pass
    def method2(self):
        pass

class GodClass:
    def method1(self):
        pass
    def method2(self):
        pass
    def method3(self):
        pass
    def method4(self):
        pass
    def method5(self):
        pass
    attr1 = 1
    attr2 = 2
    attr3 = 3
    attr4 = 4
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            temp_file = f.name
        
        try:
            detector = CodeSmellDetector(self.config)
            detections = detector.detect_smells(temp_file)
            
            # Should detect GodClass but not SmallClass
            god_class_detections = [d for d in detections if d.smell_type == 'God Class']
            self.assertEqual(len(god_class_detections), 1)
            self.assertIn('GodClass', god_class_detections[0].description)
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_large_parameter_list_detection(self):
        """Test detection of large parameter lists"""
        code = '''
def small_function(a, b):
    return a + b

def large_function(a, b, c, d, e, f):
    return a + b + c + d + e + f
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            temp_file = f.name
        
        try:
            detector = CodeSmellDetector(self.config)
            detections = detector.detect_smells(temp_file)
            
            # Should detect large_function but not small_function
            large_param_detections = [d for d in detections if d.smell_type == 'Large Parameter List']
            self.assertEqual(len(large_param_detections), 1)
            self.assertIn('large_function', large_param_detections[0].description)
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_magic_numbers_detection(self):
        """Test detection of magic numbers"""
        code = '''
def calculate_tax(amount):
    if amount > 100:  # threshold
        return amount * 0.15  # tax rate
    return amount * 0.10  # lower rate
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            temp_file = f.name
        
        try:
            detector = CodeSmellDetector(self.config)
            detections = detector.detect_smells(temp_file)
            
            # Should detect magic numbers
            magic_number_detections = [d for d in detections if d.smell_type == 'Magic Numbers']
            self.assertGreater(len(magic_number_detections), 0)
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_duplicated_code_detection(self):
        """Test detection of duplicated code"""
        code = '''
def similar_function1(x, y):
    result = x + y
    result = result * 2
    return result

def similar_function2(a, b):
    result = a + b
    result = result * 2
    return result
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            temp_file = f.name
        
        try:
            detector = CodeSmellDetector(self.config)
            detections = detector.detect_smells(temp_file)
            
            # Should detect duplicated code
            duplicated_detections = [d for d in detections if d.smell_type == 'Duplicated Code']
            self.assertGreater(len(duplicated_detections), 0)
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_feature_envy_detection(self):
        """Test detection of feature envy"""
        code = '''
class ClassA:
    def __init__(self):
        self.value = 5

class ClassB:
    def __init__(self):
        self.value = 10
    
    def method_with_feature_envy(self, obj_a):
        # This method uses obj_a more than self
        return obj_a.value * 2 + obj_a.value * 3
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            temp_file = f.name
        
        try:
            detector = CodeSmellDetector(self.config)
            detections = detector.detect_smells(temp_file)
            
            # Should detect feature envy
            feature_envy_detections = [d for d in detections if d.smell_type == 'Feature Envy']
            self.assertGreater(len(feature_envy_detections), 0)
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_config_loading(self):
        """Test configuration loading"""
        config = load_config('nonexistent.yaml')
        self.assertIsInstance(config, dict)
        self.assertIn('smells', config)
        self.assertIn('thresholds', config)
    
    def test_report_generation(self):
        """Test report generation"""
        detections = [
            type('SmellDetection', (), {
                'smell_type': 'Long Method',
                'file_path': 'test.py',
                'line_start': 1,
                'line_end': 10,
                'severity': 'High',
                'description': 'Test description',
                'suggestion': 'Test suggestion'
            })()
        ]
        
        report = generate_report(detections, ['long_method'])
        self.assertIn('CODE SMELL DETECTION REPORT', report)
        self.assertIn('LONG METHOD', report)
        self.assertIn('Test description', report)


if __name__ == '__main__':
    unittest.main()
