#!/usr/bin/env python3
"""
Code Smell Detection Application
Part 2 of the Assignment - Detects common code smells in Python source code
"""

import ast
import argparse
import yaml
import os
import sys
from typing import Dict, List, Set, Tuple, Any, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class SmellDetection:
    """Represents a detected code smell with location and details"""
    smell_type: str
    file_path: str
    line_start: int
    line_end: int
    severity: str
    description: str
    suggestion: str


class CodeSmellDetector:
    """Main detector class that analyzes Python code for various code smells"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.detected_smells: List[SmellDetection] = []
        
        # Configuration thresholds
        self.long_method_threshold = config.get('thresholds', {}).get('long_method_lines', 20)
        self.god_class_methods_threshold = config.get('thresholds', {}).get('god_class_methods', 10)
        self.god_class_attributes_threshold = config.get('thresholds', {}).get('god_class_attributes', 8)
        self.large_parameter_threshold = config.get('thresholds', {}).get('large_parameter_list', 5)
        self.duplicated_code_min_lines = config.get('thresholds', {}).get('duplicated_code_min_lines', 5)
        self.feature_envy_ratio_threshold = config.get('thresholds', {}).get('feature_envy_ratio', 0.6)
        
    def detect_smells(self, file_path: str) -> List[SmellDetection]:
        """Main method to detect all enabled code smells in a file"""
        self.detected_smells = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                source_code = file.read()
            
            tree = ast.parse(source_code, filename=file_path)
            
            # Detect each smell type if enabled
            if self.config.get('smells', {}).get('long_method', True):
                self._detect_long_methods(tree, file_path)
            
            if self.config.get('smells', {}).get('god_class', True):
                self._detect_god_classes(tree, file_path)
            
            if self.config.get('smells', {}).get('duplicated_code', True):
                self._detect_duplicated_code(tree, file_path)
            
            if self.config.get('smells', {}).get('large_parameter_list', True):
                self._detect_large_parameter_lists(tree, file_path)
            
            if self.config.get('smells', {}).get('magic_numbers', True):
                self._detect_magic_numbers(tree, file_path, source_code)
            
            if self.config.get('smells', {}).get('feature_envy', True):
                self._detect_feature_envy(tree, file_path)
                
        except SyntaxError as e:
            self.detected_smells.append(SmellDetection(
                smell_type="Syntax Error",
                file_path=file_path,
                line_start=e.lineno or 0,
                line_end=e.lineno or 0,
                severity="Error",
                description=f"Syntax error in file: {e.msg}",
                suggestion="Fix syntax errors before running smell detection"
            ))
        except Exception as e:
            self.detected_smells.append(SmellDetection(
                smell_type="Analysis Error",
                file_path=file_path,
                line_start=0,
                line_end=0,
                severity="Error",
                description=f"Error analyzing file: {str(e)}",
                suggestion="Check file encoding and structure"
            ))
        
        return self.detected_smells
    
    def _detect_long_methods(self, tree: ast.AST, file_path: str):
        """Detect methods that are too long"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Count lines in method
                method_lines = node.end_lineno - node.lineno + 1 if hasattr(node, 'end_lineno') else 1
                
                if method_lines > self.long_method_threshold:
                    self.detected_smells.append(SmellDetection(
                        smell_type="Long Method",
                        file_path=file_path,
                        line_start=node.lineno,
                        line_end=node.end_lineno if hasattr(node, 'end_lineno') else node.lineno,
                        severity="High" if method_lines > self.long_method_threshold * 2 else "Medium",
                        description=f"Method '{node.name}' has {method_lines} lines (threshold: {self.long_method_threshold})",
                        suggestion="Break down into smaller, focused methods"
                    ))
    
    def _detect_god_classes(self, tree: ast.AST, file_path: str):
        """Detect classes with too many responsibilities (God Classes)"""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                attributes = [n for n in node.body if isinstance(n, ast.Assign)]
                
                # Count class attributes (simple heuristic)
                class_attributes = 0
                for attr in attributes:
                    if isinstance(attr.value, (ast.Constant, ast.Name, ast.Call)):
                        class_attributes += 1
                
                is_god_class = False
                reasons = []
                
                if len(methods) > self.god_class_methods_threshold:
                    is_god_class = True
                    reasons.append(f"too many methods ({len(methods)} > {self.god_class_methods_threshold})")
                
                if class_attributes > self.god_class_attributes_threshold:
                    is_god_class = True
                    reasons.append(f"too many attributes ({class_attributes} > {self.god_class_attributes_threshold})")
                
                if is_god_class:
                    self.detected_smells.append(SmellDetection(
                        smell_type="God Class",
                        file_path=file_path,
                        line_start=node.lineno,
                        line_end=node.end_lineno if hasattr(node, 'end_lineno') else node.lineno,
                        severity="High",
                        description=f"Class '{node.name}' has {', '.join(reasons)}",
                        suggestion="Split into smaller, focused classes with single responsibilities"
                    ))
    
    def _detect_duplicated_code(self, tree: ast.AST, file_path: str):
        """Detect duplicated code patterns"""
        functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        
        for i, func1 in enumerate(functions):
            for j, func2 in enumerate(functions[i+1:], i+1):
                if self._are_functions_similar(func1, func2):
                    self.detected_smells.append(SmellDetection(
                        smell_type="Duplicated Code",
                        file_path=file_path,
                        line_start=func1.lineno,
                        line_end=func1.end_lineno if hasattr(func1, 'end_lineno') else func1.lineno,
                        severity="Medium",
                        description=f"Functions '{func1.name}' and '{func2.name}' contain similar code",
                        suggestion="Extract common functionality into a shared method"
                    ))
    
    def _are_functions_similar(self, func1: ast.FunctionDef, func2: ast.FunctionDef) -> bool:
        """Check if two functions are similar enough to be considered duplicated"""
        # Simple similarity check based on structure
        if len(func1.body) != len(func2.body):
            return False
        
        if len(func1.body) < self.duplicated_code_min_lines:
            return False
        
        # Check if function signatures are similar
        if len(func1.args.args) != len(func2.args.args):
            return False
        
        # Check if body structure is similar (simplified)
        similar_lines = 0
        for stmt1, stmt2 in zip(func1.body, func2.body):
            if type(stmt1) == type(stmt2):
                similar_lines += 1
        
        similarity_ratio = similar_lines / len(func1.body) if func1.body else 0
        return similarity_ratio > 0.7  # 70% similarity threshold
    
    def _detect_large_parameter_lists(self, tree: ast.AST, file_path: str):
        """Detect methods with too many parameters"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                param_count = len(node.args.args)
                
                if param_count > self.large_parameter_threshold:
                    self.detected_smells.append(SmellDetection(
                        smell_type="Large Parameter List",
                        file_path=file_path,
                        line_start=node.lineno,
                        line_end=node.lineno,
                        severity="Medium",
                        description=f"Function '{node.name}' has {param_count} parameters (threshold: {self.large_parameter_threshold})",
                        suggestion="Use data classes, dictionaries, or objects to group related parameters"
                    ))
    
    def _detect_magic_numbers(self, tree: ast.AST, file_path: str, source_code: str):
        """Detect magic numbers in the code"""
        lines = source_code.split('\n')
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                # Skip obvious non-magic numbers
                if node.value in [0, 1, -1, 2, 10, 100, 1000]:
                    continue
                
                # Check if it's in a context that suggests it might be magic
                line_num = node.lineno
                if line_num and line_num <= len(lines):
                    line = lines[line_num - 1]
                    
                    # Look for patterns that suggest magic numbers
                    if any(keyword in line.lower() for keyword in ['threshold', 'limit', 'max', 'min', 'rate', 'factor']):
                        self.detected_smells.append(SmellDetection(
                            smell_type="Magic Numbers",
                            file_path=file_path,
                            line_start=line_num,
                            line_end=line_num,
                            severity="Low",
                            description=f"Magic number '{node.value}' found on line {line_num}",
                            suggestion="Replace with named constants or configuration values"
                        ))
    
    def _detect_feature_envy(self, tree: ast.AST, file_path: str):
        """Detect methods that use other classes' data more than their own"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not node.args.args:  # Skip functions without parameters
                    continue
                
                # Count references to self vs other objects
                self_refs = 0
                other_refs = 0
                
                for child in ast.walk(node):
                    if isinstance(child, ast.Attribute):
                        if isinstance(child.value, ast.Name) and child.value.id == 'self':
                            self_refs += 1
                        else:
                            other_refs += 1
                
                total_refs = self_refs + other_refs
                if total_refs > 0:
                    other_ratio = other_refs / total_refs
                    
                    if other_ratio > self.feature_envy_ratio_threshold:
                        self.detected_smells.append(SmellDetection(
                            smell_type="Feature Envy",
                            file_path=file_path,
                            line_start=node.lineno,
                            line_end=node.end_lineno if hasattr(node, 'end_lineno') else node.lineno,
                            severity="Medium",
                            description=f"Method '{node.name}' uses other objects more than self ({other_ratio:.1%} other vs {1-other_ratio:.1%} self)",
                            suggestion="Consider moving this method to the class it uses most"
                        ))


def load_config(config_path: str) -> Dict[str, Any]:
    """Load configuration from YAML file"""
    default_config = {
        'smells': {
            'long_method': True,
            'god_class': True,
            'duplicated_code': True,
            'large_parameter_list': True,
            'magic_numbers': True,
            'feature_envy': True
        },
        'thresholds': {
            'long_method_lines': 20,
            'god_class_methods': 10,
            'god_class_attributes': 8,
            'large_parameter_list': 5,
            'duplicated_code_min_lines': 5,
            'feature_envy_ratio': 0.6
        }
    }
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
                # Merge with defaults
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                    elif isinstance(value, dict):
                        for subkey, subvalue in value.items():
                            if subkey not in config[key]:
                                config[key][subkey] = subvalue
                return config
        except Exception as e:
            print(f"Warning: Could not load config file {config_path}: {e}")
            print("Using default configuration.")
    
    return default_config


def generate_report(detections: List[SmellDetection], active_smells: List[str]) -> str:
    """Generate a formatted report of detected smells"""
    if not detections:
        return "No code smells detected! Great job!"
    
    report = []
    report.append("=" * 60)
    report.append("CODE SMELL DETECTION REPORT")
    report.append("=" * 60)
    report.append(f"Active smell detectors: {', '.join(active_smells)}")
    report.append(f"Total smells detected: {len(detections)}")
    report.append("")
    
    # Group by smell type
    by_type = {}
    for detection in detections:
        if detection.smell_type not in by_type:
            by_type[detection.smell_type] = []
        by_type[detection.smell_type].append(detection)
    
    for smell_type, smells in by_type.items():
        report.append(f"\n{smell_type.upper()} ({len(smells)} found)")
        report.append("-" * 40)
        
        for smell in smells:
            report.append(f"File: {smell.file_path}")
            report.append(f"Lines: {smell.line_start}-{smell.line_end}")
            report.append(f"Severity: {smell.severity}")
            report.append(f"Description: {smell.description}")
            report.append(f"Suggestion: {smell.suggestion}")
            report.append("")
    
    return "\n".join(report)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(description="Code Smell Detection Tool")
    parser.add_argument("files", nargs="+", help="Python files to analyze")
    parser.add_argument("--config", "-c", default="config.yaml", help="Configuration file path")
    parser.add_argument("--only", help="Only run specific smell detectors (comma-separated)")
    parser.add_argument("--exclude", help="Exclude specific smell detectors (comma-separated)")
    parser.add_argument("--output", "-o", help="Output file for report")
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    
    # Apply CLI overrides
    if args.only:
        only_smells = [s.strip() for s in args.only.split(",")]
        for smell in config['smells']:
            config['smells'][smell] = smell in only_smells
    
    if args.exclude:
        exclude_smells = [s.strip() for s in args.exclude.split(",")]
        for smell in exclude_smells:
            if smell in config['smells']:
                config['smells'][smell] = False
    
    # Get active smells
    active_smells = [smell for smell, enabled in config['smells'].items() if enabled]
    
    # Analyze files
    all_detections = []
    for file_path in args.files:
        if not os.path.exists(file_path):
            print(f"Warning: File {file_path} does not exist, skipping...")
            continue
        
        detector = CodeSmellDetector(config)
        detections = detector.detect_smells(file_path)
        all_detections.extend(detections)
    
    # Generate and output report
    report = generate_report(all_detections, active_smells)
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(report)
        print(f"Report saved to {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()
