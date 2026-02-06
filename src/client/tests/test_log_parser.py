"""Unit tests for log_parser module."""

import unittest
from pathlib import Path

from client.log_parser import parse_log_file, submit_to_service


class TestLogParser(unittest.TestCase):
    """Test cases for log_parser functions."""

    def test_parse_log_file(self):
        """Test that parse_log_file returns a list."""
        sample_log_path = Path(__file__).parent.parent.parent / "sample_logs" / "sample.log"
        if not sample_log_path.exists():
            self.skipTest("Sample log file not found")

        result = parse_log_file(str(sample_log_path))
        self.assertIsInstance(result, list)

    def test_submit_to_service(self):
        """Test that submit_to_service returns a boolean."""
        test_data = []
        result = submit_to_service("http://localhost:5000", test_data)
        self.assertIsInstance(result, bool)


if __name__ == "__main__":
    unittest.main()

