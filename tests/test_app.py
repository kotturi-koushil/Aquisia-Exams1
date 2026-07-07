from flask import url_for
from app import app
import pytest
from unittest.mock import patch

# TEST_META: scenario="Test index page", expected="200", input="GET /"
def test_index_page(client):
    response = client.get(url_for("index"))
    assert response.status_code == 200

# TEST_META: scenario="Test days page", expected="302", input="GET /days"
def test_days_page(client):
    response = client.get(url_for("days"))
    assert response.status_code == 302

# TEST_META: scenario="Test subscription page", expected="302", input="GET /subscription"
def test_subscription_page(client):
    response = client.get(url_for("subscription"))
    assert response.status_code == 302

# TEST_META: scenario="Test exams page", expected="200", input="GET /exams"
def test_exams_page(client):
    response = client.get(url_for("exams"))
    assert response.status_code == 200

# TEST_META: scenario="Test quiz page", expected="302", input="GET /quiz/1"
def test_quiz_page(client):
    response = client.get(url_for("quiz", day=1))
    assert response.status_code == 302

# TEST_META: scenario="Test login required", expected="302", input="GET /days"
def test_login_required(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("days"))
    assert response.status_code == 200

# TEST_META: scenario="Test subscription status", expected="200", input="GET /subscription"
def test_subscription_status(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("subscription"))
    assert response.status_code == 200

# TEST_META: scenario="Test payment processing", expected="200", input="POST /subscription"
@patch("app.razorpay.Client")
def test_payment_processing(mock_razorpay, client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.post(url_for("subscription"), data={"amount": 300})
    assert response.status_code == 200

# TEST_META: scenario="Test quiz with subscription", expected="200", input="GET /quiz/1"
def test_quiz_with_subscription(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("quiz", day=1))
    assert response.status_code == 200

# TEST_META: scenario="Test quiz without subscription", expected="302", input="GET /quiz/1"
def test_quiz_without_subscription(client):
    response = client.get(url_for("quiz", day=1))
    assert response.status_code == 302

# TEST_META: scenario="Test exams with questions", expected="200", input="GET /exams"
def test_exams_with_questions(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("exams"))
    assert response.status_code == 200

# TEST_META: scenario="Test subscription payment", expected="200", input="POST /subscription"
@patch("app.razorpay.Client")
def test_subscription_payment(mock_razorpay, client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.post(url_for("subscription"), data={"amount": 300})
    assert response.status_code == 200

# TEST_META: scenario="Test quiz with valid day", expected="200", input="GET /quiz/1"
def test_quiz_with_valid_day(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("quiz", day=1))
    assert response.status_code == 200

# TEST_META: scenario="Test quiz with invalid day", expected="404", input="GET /quiz/100"
def test_quiz_with_invalid_day(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("quiz", day=100))
    assert response.status_code == 404

# TEST_META: scenario="Test subscription with valid amount", expected="200", input="POST /subscription"
@patch("app.razorpay.Client")
def test_subscription_with_valid_amount(mock_razorpay, client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.post(url_for("subscription"), data={"amount": 300})
    assert response.status_code == 200

# TEST_META: scenario="Test subscription with invalid amount", expected="400", input="POST /subscription"
@patch("app.razorpay.Client")
def test_subscription_with_invalid_amount(mock_razorpay, client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.post(url_for("subscription"), data={"amount": -1})
    assert response.status_code == 400

# TEST_META: scenario="Test days page with user logged in", expected="200", input="GET /days"
def test_days_page_with_user_logged_in(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("days"))
    assert response.status_code == 200

# TEST_META: scenario="Test subscription page with user logged in", expected="200", input="GET /subscription"
def test_subscription_page_with_user_logged_in(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("subscription"))
    assert response.status_code == 200

# TEST_META: scenario="Test quiz page with user logged in", expected="200", input="GET /quiz/1"
def test_quiz_page_with_user_logged_in(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("quiz", day=1))
    assert response.status_code == 200

# TEST_META: scenario="Test exams page with user logged in", expected="200", input="GET /exams"
def test_exams_page_with_user_logged_in(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("exams"))
    assert response.status_code == 200

# TEST_META: scenario="Test subscription payment with user logged in", expected="200", input="POST /subscription"
@patch("app.razorpay.Client")
def test_subscription_payment_with_user_logged_in(mock_razorpay, client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.post(url_for("subscription"), data={"amount": 300})
    assert response.status_code == 200

# TEST_META: scenario="Test quiz with valid day and user logged in", expected="200", input="GET /quiz/1"
def test_quiz_with_valid_day_and_user_logged_in(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("quiz", day=1))
    assert response.status_code == 200

# TEST_META: scenario="Test quiz with invalid day and user logged in", expected="404", input="GET /quiz/100"
def test_quiz_with_invalid_day_and_user_logged_in(client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.get(url_for("quiz", day=100))
    assert response.status_code == 404

# TEST_META: scenario="Test subscription with valid amount and user logged in", expected="200", input="POST /subscription"
@patch("app.razorpay.Client")
def test_subscription_with_valid_amount_and_user_logged_in(mock_razorpay, client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.post(url_for("subscription"), data={"amount": 300})
    assert response.status_code == 200

# TEST_META: scenario="Test subscription with invalid amount and user logged in", expected="400", input="POST /subscription"
@patch("app.razorpay.Client")
def test_subscription_with_invalid_amount_and_user_logged_in(mock_razorpay, client):
    with client.session_transaction() as s:
        s["user_id"] = 1
    response = client.post(url_for("subscription"), data={"amount": -1})
    assert response.status_code == 400
