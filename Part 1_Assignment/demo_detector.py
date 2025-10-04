#!/usr/bin/env python3
"""
Demo script to test the Code Smell Detector on various files
"""

import subprocess
import sys
import os

def run_detector(files, options=""):
    """Run the detector with given files and options"""
    cmd = f"python code_smell_detector.py {options} {' '.join(files)}"
    print(f"\n{'='*60}")
    print(f"Running: {cmd}")
    print('='*60)
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"Error running detector: {e}")
        return False

def main():
    """Run various detector demonstrations"""
    print("Code Smell Detector Demo")
    print("========================")
    
    # Test files
    test_files = [
        "app.py",
        "sample_external.py"
    ]
    
    # Check if files exist
    existing_files = [f for f in test_files if os.path.exists(f)]
    if not existing_files:
        print("No test files found!")
        return
    
    print(f"Testing on files: {', '.join(existing_files)}")
    
    # Demo 1: Run all detectors
    print("\n1. Running all detectors...")
    run_detector(existing_files)
    
    # Demo 2: Run only specific detectors
    print("\n2. Running only Long Method and God Class detectors...")
    run_detector(existing_files, "--only 'long_method,god_class'")
    
    # Demo 3: Exclude specific detectors
    print("\n3. Running all except Magic Numbers...")
    run_detector(existing_files, "--exclude 'magic_numbers'")
    
    # Demo 4: Save report to file
    print("\n4. Saving report to file...")
    run_detector(existing_files, "--output detector_report.txt")
    
    if os.path.exists("detector_report.txt"):
        print("Report saved to detector_report.txt")
        with open("detector_report.txt", "r") as f:
            print("Report preview:")
            print(f.read()[:500] + "..." if len(f.read()) > 500 else f.read())
    
    print("\nDemo completed!")

if __name__ == "__main__":
    main()
