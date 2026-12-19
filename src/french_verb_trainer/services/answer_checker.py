"""Answer check."""


class AnswerChecker:
    """User answers against expected conjugated forms check."""

    @staticmethod
    def normalize(answer: str) -> str:  # TODO: decide how strict the answer check will be
        """Normalize an answer before comparison."""
        return answer.strip().lower().replace('’', "'")

    def check(self, user_answer: str, correct_answers: list[str]) -> bool:
        """Return True if the user's answer matches any expected variant."""
        normalized = self.normalize(user_answer)
        return normalized in {self.normalize(answer) for answer in correct_answers}
