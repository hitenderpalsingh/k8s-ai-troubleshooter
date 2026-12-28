import os
import unittest
from unittest.mock import MagicMock, patch

from k8s_troubleshooter.crew import build_crew


class BuildCrewTests(unittest.TestCase):
    @patch("k8s_troubleshooter.crew.Crew")
    @patch("k8s_troubleshooter.crew.Task")
    @patch("k8s_troubleshooter.crew.create_specialists")
    @patch("k8s_troubleshooter.crew.create_manager")
    @patch("k8s_troubleshooter.crew.LLM")
    def test_uses_openai_completion_token_parameter(
        self,
        mock_llm,
        mock_create_manager,
        mock_create_specialists,
        _mock_task,
        _mock_crew,
    ):
        mock_create_manager.return_value = MagicMock()
        mock_create_specialists.return_value = {"specialist": MagicMock()}

        with patch.dict(
            os.environ,
            {"OPENAI_API_KEY": "test-key", "OPENAI_MODEL": "openai/test-model"},
        ):
            build_crew()

        llm_options = mock_llm.call_args.kwargs
        self.assertEqual(llm_options["max_completion_tokens"], 1200)
        self.assertNotIn("max_tokens", llm_options)
        self.assertNotIn("temperature", llm_options)
        self.assertEqual(llm_options["reasoning_effort"], "none")


if __name__ == "__main__":
    unittest.main()
