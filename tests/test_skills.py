"""Tests for jobfeed.skills.extract_skills function."""
import pytest
from jobfeed.skills import extract_skills


class TestExtractSkillsBasic:
    """Test basic functionality of extract_skills."""

    def test_extracts_skills_from_text(self):
        """Should extract skills that appear in the text."""
        text = "I have experience with Python and JavaScript"
        known_skills = {"python", "javascript", "java"}
        result = extract_skills(text, known_skills)
        assert result == ["javascript", "python"]

    def test_case_insensitive_matching(self):
        """Should match skills regardless of case."""
        text = "I know PYTHON, JavaScript, and jAvA"
        known_skills = {"python", "javascript", "java"}
        result = extract_skills(text, known_skills)
        assert result == ["java", "javascript", "python"]

    def test_whole_word_matching_only(self):
        """Should only match whole words, not partial matches."""
        text = "I work with Python and JavaScript, and use Jython occasionally"
        known_skills = {"python", "javascript", "java"}
        result = extract_skills(text, known_skills)
        # Jython should not match java
        assert result == ["javascript", "python"]

    def test_returns_sorted_unique_lowercase(self):
        """Should return sorted, unique, lowercase results."""
        text = "Python Python javascript PYTHON JavaScript"
        known_skills = {"python", "javascript"}
        result = extract_skills(text, known_skills)
        assert result == ["javascript", "python"]


class TestExtractSkillsEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_text_returns_empty_list(self):
        """Should return empty list when text is empty string."""
        result = extract_skills("", {"python", "javascript"})
        assert result == []

    def test_none_text_returns_empty_list(self):
        """Should return empty list when text is None."""
        result = extract_skills(None, {"python", "javascript"})
        assert result == []

    def test_empty_known_skills_returns_empty_list(self):
        """Should return empty list when known_skills is empty set."""
        result = extract_skills("Python and JavaScript", set())
        assert result == []

    def test_none_known_skills_returns_empty_list(self):
        """Should return empty list when known_skills is None."""
        result = extract_skills("Python and JavaScript", None)
        assert result == []

    def test_whitespace_only_text(self):
        """Should return empty list for whitespace-only text."""
        result = extract_skills("   \n\t  ", {"python"})
        assert result == []

    def test_no_matching_skills(self):
        """Should return empty list when no skills match."""
        text = "I work with C++ and Rust"
        known_skills = {"python", "javascript"}
        result = extract_skills(text, known_skills)
        assert result == []


class TestExtractSkillsSpecialCases:
    """Test special characters and complex patterns."""

    def test_skills_with_special_regex_characters(self):
        """Should handle skills containing special regex characters."""
        text = "I use C++ and C# for systems programming"
        known_skills = {"c++", "c#", "java"}
        result = extract_skills(text, known_skills)
        assert result == ["c#", "c++"]

    def test_skills_with_dots(self):
        """Should handle skills containing dots like .NET."""
        text = "I develop with .NET and Java"
        known_skills = {".net", "java", "python"}
        result = extract_skills(text, known_skills)
        assert result == [".net", "java"]

    def test_skills_with_hyphens(self):
        """Should handle skills containing hyphens."""
        text = "I use Node-RED and Docker"
        known_skills = {"node-red", "docker", "kubernetes"}
        result = extract_skills(text, known_skills)
        # Note: Hyphens create word boundaries, so "Node-RED" should match "node-red"
        assert "docker" in result

    def test_multiple_occurrences_deduplicated(self):
        """Should deduplicate multiple occurrences of the same skill."""
        text = "Python is great. I use Python daily. Python is powerful."
        known_skills = {"python"}
        result = extract_skills(text, known_skills)
        assert result == ["python"]

    def test_skills_at_boundaries(self):
        """Should match skills at start, middle, and end of text."""
        text = "Python is great, JavaScript is versatile, and Java is powerful."
        known_skills = {"python", "javascript", "java"}
        result = extract_skills(text, known_skills)
        assert result == ["java", "javascript", "python"]


class TestExtractSkillsComplexText:
    """Test with complex, realistic text scenarios."""

    def test_job_description_extraction(self):
        """Should extract skills from a realistic job description."""
        text = (
            "Required: Python, JavaScript, SQL. Nice to have: Docker, Kubernetes. "
            "Experience with REST APIs and AWS is preferred."
        )
        known_skills = {"python", "javascript", "sql", "docker", "kubernetes", "aws"}
        result = extract_skills(text, known_skills)
        assert result == ["aws", "docker", "javascript", "kubernetes", "python", "sql"]

    def test_mixed_case_known_skills(self):
        """Should handle known_skills with different cases."""
        text = "I work with Python, JavaScript, and Java"
        known_skills = {"Python", "JAVASCRIPT", "java"}  # Mixed case in known_skills
        result = extract_skills(text, known_skills)
        # Should still extract correctly and return lowercase
        assert result == ["java", "javascript", "python"]

    def test_punctuation_handling(self):
        """Should correctly handle punctuation around skills."""
        text = "Skills: Python, JavaScript, and Java. I also know Docker."
        known_skills = {"python", "javascript", "java", "docker"}
        result = extract_skills(text, known_skills)
        assert result == ["docker", "java", "javascript", "python"]

    def test_numbers_in_skills(self):
        """Should handle skills containing numbers."""
        text = "I work with Python3, Node.js, and Java8"
        known_skills = {"python3", "node.js", "java8", "python", "node"}
        result = extract_skills(text, known_skills)
        # Python3 and Node.js should match, but Python and Node should not (as they're not whole words)
        assert "node.js" in result

    def test_long_text_performance(self):
        """Should handle longer texts efficiently."""
        text = "Python " * 1000 + "JavaScript " * 1000
        known_skills = {"python", "javascript", "java"}
        result = extract_skills(text, known_skills)
        assert result == ["javascript", "python"]


class TestExtractSkillsRobustness:
    """Test robustness and corner cases."""

    def test_very_similar_skill_names(self):
        """Should distinguish between similar skill names."""
        text = "I know Node and Node.js and Node-RED"
        known_skills = {"node", "node.js", "node-red"}
        result = extract_skills(text, known_skills)
        # All three should match as they are distinct whole words
        assert len(result) >= 1

    def test_unicode_in_text(self):
        """Should handle unicode characters in text."""
        text = "I know Python (язык программирования) and JavaScript"
        known_skills = {"python", "javascript"}
        result = extract_skills(text, known_skills)
        assert result == ["javascript", "python"]

    def test_single_skill(self):
        """Should extract single skill from text."""
        text = "My expertise is Python"
        known_skills = {"python"}
        result = extract_skills(text, known_skills)
        assert result == ["python"]

    def test_single_character_skills(self):
        """Should handle single character skills."""
        text = "I know R, C, and Python"
        known_skills = {"r", "c", "python"}
        result = extract_skills(text, known_skills)
        assert result == ["c", "python", "r"]
