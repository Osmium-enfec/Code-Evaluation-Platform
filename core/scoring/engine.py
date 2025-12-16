"""Scoring and test result parsing utilities."""
import json
import logging
from typing import Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TestResult:
    """Represents a single test result."""
    name: str
    passed: bool
    duration: float
    error_message: Optional[str] = None


class ScoringEngine:
    """
    Calculates scores and feedback from test results.

    Parses test output formats and generates meaningful feedback.
    """

    @staticmethod
    def parse_pytest_output(output_str: str) -> tuple[list[TestResult], int, int]:
        """
        Parse pytest human-readable output.

        Extracts test names and results from pytest output.
        Handles both passed and failed tests.

        Args:
            output_str: stdout from pytest execution

        Returns:
            Tuple of (test_results, passed_count, total_count)
        """
        import re
        results = []
        passed_count = 0
        total_count = 0

        # Extract test results from output lines
        # Pattern: test_name.py::TestClass::test_method PASSED/FAILED
        test_pattern = r'([\w/\-_.]+::\S+)\s+(PASSED|FAILED)'
        matches = re.findall(test_pattern, output_str)

        for test_name, status in matches:
            is_passed = status == "PASSED"
            if is_passed:
                passed_count += 1
            total_count += 1

            result = TestResult(
                name=test_name,
                passed=is_passed,
                duration=0,
                error_message=None if is_passed else "Test failed",
            )
            results.append(result)

        # If no tests found by regex, try to extract from summary line
        # Pattern: "X passed, Y failed in Z.XXs"
        if total_count == 0:
            summary_pattern = r'(\d+)\s+passed(?:,\s+(\d+)\s+failed)?'
            summary_match = re.search(summary_pattern, output_str)
            if summary_match:
                passed_count = int(summary_match.group(1))
                failed_count = int(summary_match.group(2) or 0)
                total_count = passed_count + failed_count

        return results, passed_count, total_count

    @staticmethod
    def parse_pytest_json(json_str: str) -> tuple[list[TestResult], int, int]:
        """
        Parse pytest JSON output format.

        Args:
            json_str: JSON string from pytest --json output

        Returns:
            Tuple of (test_results, passed_count, total_count)
        """
        try:
            data = json.loads(json_str)
            results = []
            passed_count = 0
            total_count = len(data.get("tests", []))

            for test in data.get("tests", []):
                passed = test.get("outcome") == "passed"
                if passed:
                    passed_count += 1

                result = TestResult(
                    name=test.get("nodeid", "unknown"),
                    passed=passed,
                    duration=test.get("duration", 0),
                    error_message=test.get("call", {}).get("longrepr"),
                )
                results.append(result)

            return results, passed_count, total_count
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse pytest JSON: {e}")
            return [], 0, 0

    @staticmethod
    def calculate_score(passed: int, total: int) -> float:
        """
        Calculate percentage score from test results.

        Args:
            passed: Number of passed tests
            total: Total number of tests

        Returns:
            Score as percentage (0-100)
        """
        if total == 0:
            return 0.0
        return round((passed / total) * 100, 2)

    @staticmethod
    def generate_feedback(
        results: list[TestResult],
        passed: int,
        total: int,
        stderr: Optional[str] = None,
    ) -> str:
        """
        Generate human-readable feedback from test results.

        Args:
            results: List of test results
            passed: Number of passed tests
            total: Total number of tests
            stderr: Standard error output (if any)

        Returns:
            Formatted feedback string
        """
        feedback_lines = [
            f"Test Results: {passed}/{total} tests passed",
            f"Score: {ScoringEngine.calculate_score(passed, total):.1f}%",
            "",
        ]

        if stderr and stderr.strip():
            feedback_lines.append("⚠️ Execution Errors:")
            feedback_lines.append(stderr[:500])  # Limit to first 500 chars
            feedback_lines.append("")

        # List failed tests
        failed_tests = [r for r in results if not r.passed]
        if failed_tests:
            feedback_lines.append("❌ Failed Tests:")
            for test in failed_tests[:5]:  # Show first 5 failures
                feedback_lines.append(f"  - {test.name}")
                if test.error_message:
                    feedback_lines.append(f"    {test.error_message[:100]}")
            if len(failed_tests) > 5:
                feedback_lines.append(
                    f"  ... and {len(failed_tests) - 5} more")
            feedback_lines.append("")

        # Congratulation message if all passed
        if passed == total and total > 0:
            feedback_lines.append("🎉 Excellent work! All tests passed!")

        return "\n".join(feedback_lines)
