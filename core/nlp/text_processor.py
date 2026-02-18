"""
Text Processor

Common text processing utilities.
"""

import re
from dataclasses import dataclass
from typing import Any
import unicodedata


@dataclass
class TextStats:
    """Statistics about processed text."""
    char_count: int
    word_count: int
    sentence_count: int
    paragraph_count: int
    avg_word_length: float
    avg_sentence_length: float
    reading_level: float  # Flesch-Kincaid grade level


class TextProcessor:
    """
    Text processing utilities for journalism content.
    
    Provides cleaning, normalization, and analysis functions.
    """
    
    def __init__(self):
        """Initialize text processor."""
        # Common patterns
        self._url_pattern = re.compile(
            r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+'
        )
        self._email_pattern = re.compile(
            r'[\w.+-]+@[\w-]+\.[\w.-]+'
        )
        self._whitespace_pattern = re.compile(r'\s+')
        self._sentence_pattern = re.compile(r'[.!?]+')
    
    def clean(
        self,
        text: str,
        remove_urls: bool = False,
        remove_emails: bool = False,
        normalize_whitespace: bool = True,
        normalize_unicode: bool = True,
        lowercase: bool = False,
    ) -> str:
        """
        Clean and normalize text.
        
        Args:
            text: Input text
            remove_urls: Remove URLs
            remove_emails: Remove email addresses
            normalize_whitespace: Collapse whitespace
            normalize_unicode: Normalize unicode characters
            lowercase: Convert to lowercase
            
        Returns:
            Cleaned text
        """
        result = text
        
        if normalize_unicode:
            result = unicodedata.normalize('NFKC', result)
        
        if remove_urls:
            result = self._url_pattern.sub('', result)
        
        if remove_emails:
            result = self._email_pattern.sub('', result)
        
        if normalize_whitespace:
            result = self._whitespace_pattern.sub(' ', result).strip()
        
        if lowercase:
            result = result.lower()
        
        return result
    
    def extract_sentences(self, text: str) -> list[str]:
        """
        Split text into sentences.
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        # Simple sentence splitting
        sentences = self._sentence_pattern.split(text)
        return [s.strip() for s in sentences if s.strip()]
    
    def extract_paragraphs(self, text: str) -> list[str]:
        """
        Split text into paragraphs.
        
        Args:
            text: Input text
            
        Returns:
            List of paragraphs
        """
        paragraphs = re.split(r'\n\s*\n', text)
        return [p.strip() for p in paragraphs if p.strip()]
    
    def compute_stats(self, text: str) -> TextStats:
        """
        Compute text statistics.
        
        Args:
            text: Input text
            
        Returns:
            TextStats object
        """
        words = text.split()
        sentences = self.extract_sentences(text)
        paragraphs = self.extract_paragraphs(text)
        
        word_count = len(words)
        sentence_count = len(sentences) or 1
        
        avg_word_length = (
            sum(len(w) for w in words) / word_count
            if word_count > 0 else 0
        )
        
        avg_sentence_length = word_count / sentence_count
        
        # Flesch-Kincaid Grade Level
        syllable_count = sum(self._count_syllables(w) for w in words)
        
        if word_count > 0 and sentence_count > 0:
            reading_level = (
                0.39 * (word_count / sentence_count) +
                11.8 * (syllable_count / word_count) -
                15.59
            )
        else:
            reading_level = 0
        
        return TextStats(
            char_count=len(text),
            word_count=word_count,
            sentence_count=sentence_count,
            paragraph_count=len(paragraphs),
            avg_word_length=avg_word_length,
            avg_sentence_length=avg_sentence_length,
            reading_level=max(0, reading_level),
        )
    
    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word (approximate)."""
        word = word.lower().strip()
        if not word:
            return 0
        
        vowels = 'aeiouy'
        count = 0
        prev_vowel = False
        
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not prev_vowel:
                count += 1
            prev_vowel = is_vowel
        
        # Adjust for silent e
        if word.endswith('e') and count > 1:
            count -= 1
        
        return max(1, count)
    
    def extract_quotes(self, text: str) -> list[str]:
        """
        Extract quoted text.
        
        Args:
            text: Input text
            
        Returns:
            List of quoted strings
        """
        patterns = [
            r'"([^"]*)"',
            r"'([^']*)'",
            r'"([^"]*)"',
            r''([^']*)'',
        ]
        
        quotes = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            quotes.extend(matches)
        
        return [q.strip() for q in quotes if q.strip()]
    
    def extract_numbers(self, text: str) -> list[dict[str, Any]]:
        """
        Extract numbers and their context.
        
        Args:
            text: Input text
            
        Returns:
            List of number info dicts
        """
        # Pattern for various number formats
        pattern = r'(?:[$€£]?\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)\s*(%|percent|million|billion|thousand)?'
        
        numbers = []
        for match in re.finditer(pattern, text, re.IGNORECASE):
            num_str = match.group(1).replace(',', '')
            modifier = match.group(2)
            
            try:
                value = float(num_str)
                
                # Apply modifier
                if modifier:
                    modifier_lower = modifier.lower()
                    if modifier_lower == 'million':
                        value *= 1_000_000
                    elif modifier_lower == 'billion':
                        value *= 1_000_000_000
                    elif modifier_lower == 'thousand':
                        value *= 1_000
                
                # Get context
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                context = text[start:end]
                
                numbers.append({
                    'value': value,
                    'original': match.group(0),
                    'modifier': modifier,
                    'context': context,
                    'position': match.start(),
                })
            except ValueError:
                continue
        
        return numbers
    
    def highlight_matches(
        self,
        text: str,
        pattern: str,
        before: str = "**",
        after: str = "**",
    ) -> str:
        """
        Highlight pattern matches in text.
        
        Args:
            text: Input text
            pattern: Regex pattern to highlight
            before: String to insert before match
            after: String to insert after match
            
        Returns:
            Text with highlighted matches
        """
        def replacer(match: re.Match) -> str:
            return f"{before}{match.group(0)}{after}"
        
        return re.sub(pattern, replacer, text, flags=re.IGNORECASE)
    
    def truncate(
        self,
        text: str,
        max_length: int = 500,
        suffix: str = "...",
    ) -> str:
        """
        Truncate text to maximum length.
        
        Args:
            text: Input text
            max_length: Maximum character length
            suffix: Suffix for truncated text
            
        Returns:
            Truncated text
        """
        if len(text) <= max_length:
            return text
        
        # Try to break at word boundary
        truncated = text[:max_length]
        last_space = truncated.rfind(' ')
        
        if last_space > max_length * 0.8:
            truncated = truncated[:last_space]
        
        return truncated.rstrip() + suffix
