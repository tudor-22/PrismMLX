import unittest

from mlx_engine.dflash import wants_dflash


class DFlashRoutingTests(unittest.TestCase):
    def test_math_and_reasoning_prompts_use_the_drafter(self):
        prompts = (
            "What is 17 times 24? Show your work.",
            "What is two plus two?",
            "Calculate the probability of an outage.",
            "Solve the equation for x.",
            "What is 17 * 24?",
            "Analyze this weekly sales data. Report the total and week-over-week change.",
            "Compare these product options by cost and choose one.",
        )
        for prompt in prompts:
            with self.subTest(prompt=prompt):
                self.assertTrue(wants_dflash(prompt))

    def test_everyday_conversation_stays_on_target_decoding(self):
        prompts = (
            "Say hello and tell me one interesting fact about the ocean.",
            "Explain why leaves change colour in autumn.",
            "What is the difference between weather and climate?",
            "Give me three ideas for a healthy breakfast.",
            "Sometimes I like to take a long walk after dinner.",
            "Meet me on 7/15 for lunch.",
        )
        for prompt in prompts:
            with self.subTest(prompt=prompt):
                self.assertFalse(wants_dflash(prompt))

    def test_implementation_requests_keep_using_the_drafter(self):
        for prompt in (
            "Write a Python function that merges two sorted lists.",
            "Implement a thread-safe queue in Rust.",
            "Write a class for an LRU cache.",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(wants_dflash(prompt))

    def test_structured_generation_uses_the_drafter(self):
        prompts = (
            "Return only valid JSON with name and price keys.",
            "Extract the invoice number and due date from the text.",
            "Write a PostgreSQL query returning active customers.",
            "Create a JSON object for this product.",
        )
        for prompt in prompts:
            with self.subTest(prompt=prompt):
                self.assertTrue(wants_dflash(prompt))

    def test_freeform_transform_tasks_stay_on_target_decoding(self):
        prompts = (
            "Translate the following paragraph into French.",
            "Summarize these meeting notes into a short update.",
            "Classify this review as positive, negative or neutral.",
        )
        for prompt in prompts:
            with self.subTest(prompt=prompt):
                self.assertFalse(wants_dflash(prompt))


if __name__ == "__main__":
    unittest.main()
