# Code Smell Detection Application

## Overview

This is Part 2 of the Code Smell Detection Assignment. The application detects six common code smells in Python source code:

1. **Long Method** - Methods that are too long (configurable threshold)
2. **God Class (Blob)** - Classes with too many responsibilities
3. **Duplicated Code** - Similar code patterns across functions
4. **Large Parameter List** - Functions with too many parameters
5. **Magic Numbers** - Hard-coded numeric values without explanation
6. **Feature Envy** - Methods that use other classes' data more than their own

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Make the detector executable (optional):
```bash
chmod +x code_smell_detector.py
```

## Usage

### Basic Usage

Analyze a single file:
```bash
python code_smell_detector.py app.py
```

Analyze multiple files:
```bash
python code_smell_detector.py app.py sample_external.py
```

### Configuration

The detector uses `config.yaml` for configuration. You can modify thresholds and enable/disable specific detectors:

```yaml
smells:
  long_method: true
  god_class: true
  duplicated_code: true
  large_parameter_list: true
  magic_numbers: true
  feature_envy: true

thresholds:
  long_method_lines: 20
  god_class_methods: 10
  god_class_attributes: 8
  large_parameter_list: 5
  duplicated_code_min_lines: 5
  feature_envy_ratio: 0.6
```

### CLI Options

- `--config, -c`: Specify custom config file (default: config.yaml)
- `--only`: Run only specific detectors (comma-separated)
- `--exclude`: Exclude specific detectors (comma-separated)
- `--output, -o`: Save report to file

### Examples

Run only Long Method and God Class detectors:
```bash
python code_smell_detector.py --only "long_method,god_class" app.py
```

Exclude Magic Numbers detection:
```bash
python code_smell_detector.py --exclude "magic_numbers" app.py
```

Save report to file:
```bash
python code_smell_detector.py --output report.txt app.py
```

Use custom config:
```bash
python code_smell_detector.py --config my_config.yaml app.py
```

## Detection Logic

### Long Method
- **Threshold**: Configurable (default: 20 lines)
- **Logic**: Counts lines in method body
- **Severity**: High if >2x threshold, Medium otherwise

### God Class
- **Thresholds**: Methods (default: 10), Attributes (default: 8)
- **Logic**: Counts methods and class-level assignments
- **Severity**: High

### Duplicated Code
- **Threshold**: Minimum lines for comparison (default: 5)
- **Logic**: Compares function structure and similarity ratio (70%)
- **Severity**: Medium

### Large Parameter List
- **Threshold**: Parameter count (default: 5)
- **Logic**: Counts function parameters
- **Severity**: Medium

### Magic Numbers
- **Logic**: Identifies numeric literals in contexts suggesting configuration values
- **Keywords**: threshold, limit, max, min, rate, factor
- **Severity**: Low

### Feature Envy
- **Threshold**: Ratio of other-object usage vs self usage (default: 60%)
- **Logic**: Counts attribute accesses to self vs other objects
- **Severity**: Medium

## Testing

Run unit tests:
```bash
python -m unittest discover -s tests -p "test_*.py"
```

Test on the smelly code:
```bash
python code_smell_detector.py app.py
```

Test on external sample:
```bash
python code_smell_detector.py sample_external.py
```

## Output Format

The detector generates a comprehensive report including:
- List of active smell detectors
- Total number of smells detected
- Grouped results by smell type
- File locations and line ranges
- Severity levels
- Descriptions and suggestions

## Example Output

```
============================================================
CODE SMELL DETECTION REPORT
============================================================
Active smell detectors: long_method, god_class, duplicated_code, large_parameter_list, magic_numbers, feature_envy
Total smells detected: 8

LONG METHOD (2 found)
----------------------------------------
File: app.py
Lines: 79-165
Severity: High
Description: Method 'process_order' has 87 lines (threshold: 20)
Suggestion: Break down into smaller, focused methods

GOD CLASS (1 found)
----------------------------------------
File: app.py
Lines: 20-169
Severity: High
Description: Class 'MegaApp' has too many methods (8 > 10), too many attributes (4 > 8)
Suggestion: Split into smaller, focused classes with single responsibilities
```

## Files

- `code_smell_detector.py` - Main detector application
- `config.yaml` - Configuration file
- `requirements.txt` - Python dependencies
- `tests/test_detector.py` - Unit tests
- `sample_external.py` - External test file with code smells
- `README_detector.md` - This documentation
