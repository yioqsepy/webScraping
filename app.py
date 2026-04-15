"""
Flask web application for the web scraper.
"""
from flask import Flask, render_template, request, jsonify

from web_scraper import WebScraper


app = Flask(__name__)
scraper = WebScraper()


@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/api/scrape', methods=['POST'])
def scrape():
    """API endpoint to scrape and search a URL."""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    url = data.get('url', '').strip()
    query = data.get('query', '').strip()
    remove_ads = data.get('remove_ads', False)

    if not url:
        return jsonify({'error': 'URL is required'}), 400

    if not query:
        return jsonify({'error': 'Query is required'}), 400

    try:
        html = scraper.fetch_page(url, remove_ads=remove_ads)
        matches = scraper.search_text(html, query)
        text_preview = scraper.extract_text(html)[:500]
        page_info = scraper.get_page_info(html)

        return jsonify({
            'success': True,
            'url': url,
            'query': query,
            'remove_ads': remove_ads,
            'matches_count': len(matches),
            'matches': matches[:20],
            'text_preview': text_preview,
            'page_title': page_info.get('title', 'Sin título')
        })

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except RuntimeError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500


@app.route('/api/clean-page', methods=['POST'])
def clean_page():
    """API endpoint to fetch and clean a page (remove ads only, no search)."""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    url = data.get('url', '').strip()
    remove_ads = data.get('remove_ads', True)

    if not url:
        return jsonify({'error': 'URL is required'}), 400

    try:
        html = scraper.fetch_page(url, remove_ads=remove_ads)
        text_preview = scraper.extract_text(html)[:3000]
        page_info = scraper.get_page_info(html)

        return jsonify({
            'success': True,
            'url': url,
            'text_preview': text_preview,
            'page_title': page_info.get('title', 'Sin título'),
            'has_article': page_info.get('has_article', False)
        })

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except RuntimeError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=False, host='127.0.0.1', port=5000, threaded=True)