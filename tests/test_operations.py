"""Offline regression tests for Jira operations (no Jira or Groq credentials needed)."""

import unittest
from unittest.mock import patch

from jira_api import operations


class JiraOperationTests(unittest.TestCase):
    def test_adf_text(self):
        self.assertEqual(
            operations._adf_text("Hello")["content"][0]["content"][0]["text"],
            "Hello",
        )

    def test_get_issue_requires_key(self):
        with self.assertRaisesRegex(ValueError, "issue_key"):
            operations.get_issue_details("  ")

    def test_search_rejects_empty_jql(self):
        with self.assertRaisesRegex(ValueError, "jql"):
            operations.search_issues("  ")

    def test_search_rejects_invalid_limit(self):
        with self.assertRaisesRegex(ValueError, "max_results"):
            operations.search_issues("project = DEMO", 101)

    @patch("jira_api.operations._jira_request")
    def test_search_uses_jira_search_jql(self, request):
        request.return_value = {"issues": []}
        operations.search_issues("project = DEMO", 5)
        request.assert_called_once_with(
            "POST",
            "/search/jql",
            body={
                "jql": "project = DEMO",
                "maxResults": 5,
                "fields": operations.SEARCH_FIELDS.split(","),
            },
        )

    @patch("jira_api.operations._jira_request")
    def test_create_issue_converts_description_to_adf(self, request):
        request.return_value = {"key": "DEMO-1"}
        result = operations.create_issue("DEMO", "Example", "Task", "Details")
        self.assertEqual(result["key"], "DEMO-1")
        fields = request.call_args.kwargs["body"]["fields"]
        self.assertEqual(fields["description"]["type"], "doc")
        self.assertEqual(fields["description"]["content"][0]["content"][0]["text"], "Details")

    def test_create_issue_rejects_missing_summary(self):
        with self.assertRaisesRegex(ValueError, "must not be empty"):
            operations.create_issue("DEMO", " ", "Task")

    @patch("jira_api.operations._get_transitions")
    def test_transition_rejects_unavailable_status(self, transitions):
        transitions.return_value = [{"id": "1", "name": "Start Progress", "to": {"name": "In Progress"}}]
        with self.assertRaisesRegex(ValueError, "Available target statuses: In Progress"):
            operations.transition_issue("DEMO-1", "Done")

    @patch("jira_api.operations._get_transitions")
    @patch("jira_api.operations._jira_request")
    def test_transition_executes_matching_status(self, request, transitions):
        transitions.return_value = [{"id": "31", "name": "Done", "to": {"name": "Done"}}]
        operations.transition_issue("DEMO-1", "Done")
        request.assert_called_once_with(
            "POST",
            "/issue/DEMO-1/transitions",
            body={"transition": {"id": "31"}},
        )

    @patch("jira_api.operations._jira_request")
    def test_add_comment_uses_adf(self, request):
        request.return_value = {"id": "100"}
        operations.add_comment("DEMO-1", "Review this")
        self.assertEqual(request.call_args.kwargs["body"]["body"]["type"], "doc")


if __name__ == "__main__":
    unittest.main()
