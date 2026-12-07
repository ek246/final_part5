# tests/e2e/test_e2e.py

import pytest  # Import the pytest framework for writing and running tests
from playwright.sync_api import expect, Page
from time import time_ns

# The following decorators and functions define E2E tests for the FastAPI calculator application.

@pytest.mark.e2e
def test_hello_world(page, fastapi_server):
    """
    Test that the homepage displays "Hello World".

    This test verifies that when a user navigates to the homepage of the application,
    the main header (`<h1>`) correctly displays the text "Hello World". This ensures
    that the server is running and serving the correct template.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto('http://localhost:8000')
    
    # Use an assertion to check that the text within the first <h1> tag is exactly "Hello World".
    # If the text does not match, the test will fail.
    assert page.inner_text('h1') == 'Hello World'

@pytest.mark.e2e
def test_calculator_add(page, fastapi_server):
    """
    Test the addition functionality of the calculator.

    This test simulates a user performing an addition operation using the calculator
    on the frontend. It fills in two numbers, clicks the "Add" button, and verifies
    that the result displayed is correct.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto('http://localhost:8000')
    
    # Fill in the first number input field (with id 'a') with the value '10'.
    page.fill('#a', '10')
    
    # Fill in the second number input field (with id 'b') with the value '5'.
    page.fill('#b', '5')
    
    # Click the button that has the exact text "Add". This triggers the addition operation.
    page.click('button:text("Add")')
    
    # Use an assertion to check that the text within the result div (with id 'result') is exactly "Result: 15".
    # This verifies that the addition operation was performed correctly and the result is displayed as expected.
    expect(page.locator("#result")).to_have_text("Result: 15")

@pytest.mark.e2e
def test_calculator_divide_by_zero(page, fastapi_server):
    """
    Test the divide by zero functionality of the calculator.

    This test simulates a user attempting to divide a number by zero using the calculator.
    It fills in the numbers, clicks the "Divide" button, and verifies that the appropriate
    error message is displayed. This ensures that the application correctly handles invalid
    operations and provides meaningful feedback to the user.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto('http://localhost:8000')
    
    # Fill in the first number input field (with id 'a') with the value '10'.
    page.fill('#a', '10')
    
    # Fill in the second number input field (with id 'b') with the value '0', attempting to divide by zero.
    page.fill('#b', '0')
    
    # Click the button that has the exact text "Divide". This triggers the division operation.
    page.click('button:text("Divide")')
    
    # Use an assertion to check that the text within the result div (with id 'result') is exactly
    # "Error: Cannot divide by zero!". This verifies that the application handles division by zero
    # gracefully and displays the correct error message to the user.
    expect(page.locator("#result")).to_have_text(
    "Error: Cannot divide by zero!")
def test_register_with_good_data(page: Page):
    page.goto("http://127.0.0.1:8000/register")
    username = f"test{time_ns()}"
    page.get_by_label("Username", exact=True).fill(username)
    page.get_by_label("Email", exact=True).fill(f"{username}@example.com")
    page.get_by_label("Password", exact=True).fill("FakePassword123")

    with page.expect_response(
        lambda response: response.url.endswith("/register")
        and response.request.method == "POST",
        timeout=15_000,
    ) as registration:
        page.get_by_role("button", name="Register", exact=True).click()

    response = registration.value
    assert response.status == 201, response.text()
    expect(page.get_by_role("status")).to_have_text(
        "Registration complete. You can login"
        )
        
def test_login_with_good_data(page: Page, fastapi_server):
    page.goto("http://127.0.0.1:8000/login")
    username = f"test{time_ns()}"
    email = f"{username}@example.com"
    password = "FakePassword123"

    registration = page.request.post(
        "http://127.0.0.1:8000/register",
        data={"username": username, "email": email, "password": password},
    )
    assert registration.status == 201, registration.text()

    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Log In", exact=True).click()
    expect(page.get_by_role("status")).to_have_text(
    f"Login successful. Welcome, {username}.", timeout = 15_000,)
def test_register_with_bad_password(page: Page):
     page.goto("http://127.0.0.1:8000/register")
     username = f"test{time_ns()}"
     page.get_by_label("Username", exact=True).fill(username)
     page.get_by_label("Email", exact=True).fill(f"{username}@example.com")
     page.get_by_label("Password", exact=True).fill("F")
     page.get_by_role("button", name="Register", exact= True).click()
     expect(page.get_by_role("status")).to_have_text("Password is too short. It must be at least 8 characters long.")
def test_login_with_wrong_password(page: Page):
     page.goto("http://127.0.0.1:8000/login")
     page.get_by_label("Email", exact=True).fill("fakeUser@example.com")
     page.get_by_label("Password", exact=True).fill("FakePassword345")
    
     page.get_by_role("button", name="Log In", exact= True).click()
     expect(page.get_by_role("status")).to_have_text("Invalid email or password.")
        

     




    
