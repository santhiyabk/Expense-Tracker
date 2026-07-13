import unittest
import os
import sys

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app
from utils.validators import validate_email, validate_password, validate_amount, validate_date
from controllers.helpers import calculate_percentage

class TestValidators(unittest.TestCase):
    """Phase 14: Unit Testing for Validation Utilities"""

    def test_email_validator(self):
        self.assertTrue(validate_email("user@example.com"))
        self.assertTrue(validate_email("admin.finance@tracker.co.in"))
        self.assertFalse(validate_email("userexample.com"))
        self.assertFalse(validate_email("user@example"))
        self.assertFalse(validate_email(""))

    def test_password_validator(self):
        # Admin password or strong passwords
        valid, msg = validate_password("Admin@123")
        self.assertTrue(valid)
        
        valid, msg = validate_password("weak")
        self.assertFalse(valid)
        self.assertIn("at least 8 characters", msg)

    def test_amount_validator(self):
        self.assertTrue(validate_amount("10.50"))
        self.assertTrue(validate_amount("100"))
        self.assertFalse(validate_amount("-15.00"))
        self.assertFalse(validate_amount("abc"))
        self.assertFalse(validate_amount(""))

    def test_date_validator(self):
        self.assertTrue(validate_date("2026-07-13"))
        self.assertFalse(validate_date("13/07/2026"))
        self.assertFalse(validate_date("2026-13-45"))
        self.assertFalse(validate_date(""))


class TestHelpers(unittest.TestCase):
    """Phase 14: Unit Testing for Helper Utilities"""

    def test_percentage_calculation(self):
        self.assertEqual(calculate_percentage(50, 100), 50.0)
        self.assertEqual(calculate_percentage(0, 100), 0.0)
        self.assertEqual(calculate_percentage(120, 100), 120.0)
        self.assertEqual(calculate_percentage(10, 0), 0.0)


class TestFlaskIntegration(unittest.TestCase):
    """Phase 14: Integration & Route Testing using Flask Test Client"""

    def setUp(self):
        # Configure app for testing
        os.environ['FLASK_ENV'] = 'testing'
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        self.app_context.pop()

    def test_login_page_renders(self):
        response = self.client.get('/auth/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Sign In', response.data)

    def test_register_page_renders(self):
        response = self.client.get('/auth/register')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Create Account', response.data)

    def test_dashboard_redirects_unauthenticated(self):
        response = self.client.get('/dashboard')
        # Should redirect to login
        self.assertEqual(response.status_code, 302)
        self.assertIn('/auth/login', response.headers['Location'])


if __name__ == '__main__':
    unittest.main()
