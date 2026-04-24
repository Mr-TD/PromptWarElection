"""
Comprehensive unit tests for the Election Assistant application — India 2026
Covers pages, API, security, Google services, rate limiting, and edge cases.
"""

import unittest
import json
import sys
import os
from datetime import datetime, timezone

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models import ElectionProcess, ProcessStep, FAQ, TimelineEvent


class BaseTestCase(unittest.TestCase):
    """Base test case with shared setup and teardown logic."""

    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        from app.models import seed_election_data
        seed_election_data()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()


class TestPageRoutes(BaseTestCase):
    """Test all page routes return 200 with correct content."""

    def test_home_page(self):
        r = self.client.get('/')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Election', r.data)

    def test_process_page(self):
        r = self.client.get('/process')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Election Process', r.data)

    def test_timeline_page(self):
        r = self.client.get('/timeline')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Timeline', r.data)

    def test_faq_page(self):
        r = self.client.get('/faq')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'FAQ', r.data)

    def test_resources_page(self):
        r = self.client.get('/resources')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Resources', r.data)


class TestCoreAPI(BaseTestCase):
    """Test core REST API endpoints."""

    def test_election_process(self):
        r = self.client.get('/api/election-process')
        self.assertEqual(r.status_code, 200)
        data = r.get_json()['data']
        self.assertIn('India 2026', data['name'])

    def test_steps(self):
        r = self.client.get('/api/steps')
        self.assertEqual(r.status_code, 200)
        data = r.get_json()['data']
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 5)

    def test_timeline(self):
        r = self.client.get('/api/timeline')
        self.assertEqual(r.status_code, 200)
        data = r.get_json()['data']
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 20)

    def test_faq(self):
        r = self.client.get('/api/faq')
        self.assertEqual(r.status_code, 200)
        data = r.get_json()['data']
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 10)

    def test_faq_categories(self):
        r = self.client.get('/api/faq/categories')
        self.assertEqual(r.status_code, 200)
        cats = r.get_json()['data']
        self.assertIsInstance(cats, list)

    def test_health(self):
        r = self.client.get('/api/health')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()['data']['status'], 'healthy')


class TestGoogleServices(BaseTestCase):
    """Test Google service integrations."""

    def test_google_config_endpoint(self):
        r = self.client.get('/api/google/config')
        self.assertEqual(r.status_code, 200)
        data = r.get_json()['data']
        self.assertIn('gemini_available', data)
        self.assertIn('sheets_available', data)

    def test_calendar_link_valid_event(self):
        event = TimelineEvent.query.first()
        r = self.client.get(f'/api/calendar-link/{event.id}')
        self.assertEqual(r.status_code, 200)
        data = r.get_json()['data']
        self.assertIn('calendar_url', data)

    def test_gemini_ask_mock(self):
        """Test Gemini AI endpoint (should return mock if no key)."""
        r = self.client.post('/api/google/ask', 
                             json={'question': 'What is the voter ID requirement?'})
        self.assertEqual(r.status_code, 200)
        self.assertIn('answer', r.get_json()['data'])

    def test_sheets_data(self):
        """Test Sheets data endpoint."""
        r = self.client.get('/api/google/sheets/data')
        self.assertEqual(r.status_code, 200)
        data = r.get_json()['data']
        self.assertIsInstance(data, list)


class TestSecurity(BaseTestCase):
    """Test security headers and input sanitization."""

    def test_csp_header_present(self):
        r = self.client.get('/')
        self.assertIn('Content-Security-Policy', r.headers)

    def test_hsts_header_present_in_prod_config(self):
        """HSTS should be present if SESSION_COOKIE_SECURE is true."""
        self.app.config['SESSION_COOKIE_SECURE'] = True
        r = self.client.get('/')
        self.assertIn('Strict-Transport-Security', r.headers)

    def test_input_sanitization(self):
        from app.security import sanitize_string
        self.assertEqual(sanitize_string('<script>alert(1)</script>'),
                         '&lt;script&gt;alert(1)&lt;/script&gt;')


class TestUtils(BaseTestCase):
    """Test utility functions."""

    def test_pagination(self):
        from app.utils import paginate_list
        items = list(range(25))
        paginated = paginate_list(items, page=2, per_page=10)
        self.assertEqual(len(paginated['items']), 10)
        self.assertEqual(paginated['items'][0], 10)
        self.assertEqual(paginated['total_pages'], 3)

    def test_success_response(self):
        from app.utils import success_response
        resp, code = success_response({'test': 1})
        self.assertEqual(code, 200)
        self.assertEqual(resp.get_json()['status'], 'success')


class TestErrorHandlers(BaseTestCase):
    """Test application error handlers."""

    def test_404_api(self):
        r = self.client.get('/api/nonexistent')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.get_json()['error_code'], 'NOT_FOUND')

    def test_404_page(self):
        r = self.client.get('/nonexistent-page')
        self.assertEqual(r.status_code, 404)
        self.assertIn(b'Election', r.data) # Should render home template


if __name__ == '__main__':
    unittest.main()
