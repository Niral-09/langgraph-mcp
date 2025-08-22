#!/usr/bin/env python3
"""Test runner script for MCP Scraper."""

import sys
import subprocess
import argparse
from pathlib import Path

# Add the parent directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent))


def run_unit_tests(verbose=False, coverage=False):
    """Run unit tests."""
    cmd = ["python", "-m", "pytest", "tests/"]
    
    if verbose:
        cmd.append("-v")
    
    if coverage:
        cmd.extend([
            "--cov=mcp_scraper",
            "--cov-report=html:tests/coverage_html",
            "--cov-report=term-missing"
        ])
    
    # Exclude integration tests for unit test run
    cmd.extend([
        "--ignore=tests/test_integration.py",
        "--tb=short"
    ])
    
    print("🧪 Running unit tests...")
    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    return result.returncode == 0


def run_integration_tests(verbose=False):
    """Run integration tests."""
    cmd = ["python", "-m", "pytest", "tests/test_integration.py"]
    
    if verbose:
        cmd.append("-v")
    
    cmd.append("--tb=short")
    
    print("🔗 Running integration tests...")
    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    return result.returncode == 0


def run_all_tests(verbose=False, coverage=False):
    """Run all tests."""
    cmd = ["python", "-m", "pytest", "tests/"]
    
    if verbose:
        cmd.append("-v")
    
    if coverage:
        cmd.extend([
            "--cov=mcp_scraper",
            "--cov-report=html:tests/coverage_html",
            "--cov-report=term-missing"
        ])
    
    cmd.append("--tb=short")
    
    print("🧪 Running all tests...")
    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    return result.returncode == 0


def run_specific_test(test_path, verbose=False):
    """Run a specific test file or test function."""
    cmd = ["python", "-m", "pytest", test_path]
    
    if verbose:
        cmd.append("-v")
    
    cmd.append("--tb=short")
    
    print(f"🎯 Running specific test: {test_path}")
    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    return result.returncode == 0


def validate_dutch_sites():
    """Validate against Dutch e-commerce sites."""
    print("🇳🇱 Validating Dutch e-commerce sites...")
    
    # This would run actual validation against Dutch sites
    # For now, just run the relevant tests
    cmd = [
        "python", "-m", "pytest", 
        "tests/test_url_validation.py::TestURLValidator::test_dutch_ecommerce_sites",
        "tests/test_platform_detection.py::TestPlatformDetector::test_dutch_ecommerce_patterns",
        "tests/test_integration.py::TestIntegration::test_dutch_ecommerce_integration",
        "-v"
    ]
    
    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    return result.returncode == 0


def check_test_environment():
    """Check if test environment is properly set up."""
    print("🔍 Checking test environment...")
    
    try:
        import pytest
        import pytest_asyncio
        import pytest_mock
        print("✅ pytest and plugins installed")
    except ImportError as e:
        print(f"❌ Missing test dependency: {e}")
        print("💡 Install with: pip install -r tests/requirements.txt")
        return False
    
    try:
        # Check if main package can be imported
        import mcp_scraper
        print("✅ mcp_scraper package can be imported")
    except ImportError as e:
        print(f"❌ Cannot import mcp_scraper: {e}")
        print("💡 Install with: pip install -e .")
        return False
    
    # Check test files exist
    test_files = [
        "tests/test_url_validation.py",
        "tests/test_platform_detection.py",
        "tests/test_scraping_service.py",
        "tests/test_integration.py"
    ]
    
    missing_files = []
    for test_file in test_files:
        if not Path(test_file).exists():
            missing_files.append(test_file)
    
    if missing_files:
        print(f"❌ Missing test files: {missing_files}")
        return False
    
    print("✅ Test environment is ready")
    return True


def generate_test_report():
    """Generate comprehensive test report."""
    print("📊 Generating test report...")
    
    cmd = [
        "python", "-m", "pytest", "tests/",
        "--cov=mcp_scraper",
        "--cov-report=html:tests/coverage_html",
        "--cov-report=xml:tests/coverage.xml",
        "--html=tests/report.html",
        "--self-contained-html",
        "--tb=short"
    ]
    
    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    
    if result.returncode == 0:
        print("✅ Test report generated:")
        print("   📄 HTML Report: tests/report.html")
        print("   📊 Coverage Report: tests/coverage_html/index.html")
        print("   📋 Coverage XML: tests/coverage.xml")
    
    return result.returncode == 0


def main():
    """Main test runner."""
    parser = argparse.ArgumentParser(description="MCP Scraper Test Runner")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--coverage", "-c", action="store_true", help="Generate coverage report")
    
    subparsers = parser.add_subparsers(dest="command", help="Test commands")
    
    # Unit tests
    unit_parser = subparsers.add_parser("unit", help="Run unit tests")
    
    # Integration tests
    integration_parser = subparsers.add_parser("integration", help="Run integration tests")
    
    # All tests
    all_parser = subparsers.add_parser("all", help="Run all tests")
    
    # Specific test
    specific_parser = subparsers.add_parser("test", help="Run specific test")
    specific_parser.add_argument("path", help="Test file or function path")
    
    # Dutch validation
    dutch_parser = subparsers.add_parser("dutch", help="Validate Dutch e-commerce sites")
    
    # Environment check
    env_parser = subparsers.add_parser("check", help="Check test environment")
    
    # Generate report
    report_parser = subparsers.add_parser("report", help="Generate comprehensive test report")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    success = True
    
    try:
        if args.command == "unit":
            success = run_unit_tests(args.verbose, args.coverage)
        elif args.command == "integration":
            success = run_integration_tests(args.verbose)
        elif args.command == "all":
            success = run_all_tests(args.verbose, args.coverage)
        elif args.command == "test":
            success = run_specific_test(args.path, args.verbose)
        elif args.command == "dutch":
            success = validate_dutch_sites()
        elif args.command == "check":
            success = check_test_environment()
        elif args.command == "report":
            success = generate_test_report()
    except KeyboardInterrupt:
        print("\n⏹️ Tests interrupted by user")
        success = False
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        success = False
    
    if success:
        print("🎉 Tests completed successfully!")
        sys.exit(0)
    else:
        print("💥 Tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
