"""Tests for the web scraper module."""
import pytest
from unittest.mock import Mock, patch
from web_scraper import WebScraper


@pytest.fixture
def scraper():
    """Create a scraper instance for testing."""
    return WebScraper(timeout=10)


class TestWebScraperInit:
    """Tests for WebScraper initialization."""

    def test_default_timeout(self):
        scraper = WebScraper()
        assert scraper.timeout == 30

    def test_custom_timeout(self):
        scraper = WebScraper(timeout=60)
        assert scraper.timeout == 60


class TestValidateUrl:
    """Tests for URL validation."""

    def test_valid_https_url(self, scraper):
        assert scraper.validate_url("https://example.com") is True

    def test_valid_http_url(self, scraper):
        assert scraper.validate_url("http://example.com") is True

    def test_invalid_url_no_scheme(self, scraper):
        assert scraper.validate_url("example.com") is False

    def test_invalid_url_empty(self, scraper):
        assert scraper.validate_url("") is False


class TestFetchPage:
    """Tests for page fetching."""

    @patch('web_scraper.scraper.requests.Session.get')
    def test_fetch_page_success(self, mock_get, scraper):
        mock_response = Mock()
        mock_response.text = "<html>Test</html>"
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = scraper.fetch_page("https://example.com")
        assert result == "<html>Test</html>"

    def test_fetch_page_invalid_url(self, scraper):
        with pytest.raises(ValueError, match="Invalid URL"):
            scraper.fetch_page("not-a-url")

    @patch('web_scraper.scraper.requests.Session.get')
    def test_fetch_page_adds_https(self, mock_get, scraper):
        mock_response = Mock()
        mock_response.text = "<html>Test</html>"
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        scraper.fetch_page("example.com")
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        assert call_args[0][0].startswith("https://")


class TestSearchText:
    """Tests for text searching."""

    def test_search_text_empty_query(self, scraper):
        html = "<html><body>Test content</body></html>"
        result = scraper.search_text(html, "")
        assert result == []

    def test_search_text_no_matches(self, scraper):
        html = "<html><body>Test content</body></html>"
        result = scraper.search_text(html, "nonexistent")
        assert result == []

    def test_search_text_single_match(self, scraper):
        html = "<html><body>Hello world</body></html>"
        result = scraper.search_text(html, "world")
        assert len(result) == 1
        assert result[0]['match'] == 'world'

    def test_search_text_case_insensitive(self, scraper):
        html = "<html><body>Hello WORLD</body></html>"
        result = scraper.search_text(html, "world")
        assert len(result) == 1

    def test_search_text_multiple_matches(self, scraper):
        html = "<html><body>Hello world and world again</body></html>"
        result = scraper.search_text(html, "world")
        assert len(result) == 2


class TestExtractText:
    """Tests for text extraction."""

    def test_extract_simple_html(self, scraper):
        html = "<html><body><p>Hello World</p></body></html>"
        result = scraper.extract_text(html)
        assert "Hello World" in result

    def test_extract_removes_scripts(self, scraper):
        html = "<html><body><script>alert('x')</script><p>Visible</p></body></html>"
        result = scraper.extract_text(html)
        assert "alert" not in result
        assert "Visible" in result