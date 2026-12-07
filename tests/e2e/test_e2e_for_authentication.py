import pytest  # Import the pytest framework for writing and running tests
from time import time_ns
from playwright.sync_api import expect, Page

BASE_URL = 'http://127.0.0.1:8000'  # Define the base URL for the FastAPI application
HISTORY = f"{BASE_URL}/calculation-history"  # Define the URL for the calculation history page
CALCULATIONS = f"{BASE_URL}/calculations"  # Define the URL for the calculations page
PASSWORD = "testpassword"  # Define a test password for authentication
INPUTS = {"a": 10, "b": 5, "type": "divide"}  # Define test input values for calculations


pytestmark = pytest.mark.e2e  # Mark all tests in this module as end-to-end tests

def register_user(page):
    """
    Register a user for testing purposes.

    This function navigates to the registration page, fills in the username and password fields,
    and submits the registration form. It is used to set up a test user for authentication tests.
    """
    test_username = f"testuser_{time_ns()}"  # Generate a unique username using the current time in nanoseconds
    test_email = f"{test_username}@example.com"  # Generate a unique email address for the test user

    response = page.request.post(
        f"{BASE_URL}/register",
        data={"username": test_username, "email": test_email, "password": PASSWORD},
    )
    assert response.status == 201, response.text()  # Assert that the registration was successful   
    return test_username, test_email  # Return the test username and email for further use in tests

def sign_in_user(page):
    """
    Sign in a user for testing purposes.

    This function navigates to the login page, fills in the username and password fields,
    and submits the login form. It is used to authenticate a test user for further testing.
    """
    test_username, test_email = register_user(page)  # Register a new test user
    page.goto(f"{BASE_URL}/login")  # Navigate to the login page
    page.get_by_label("Email", exact=True).fill(test_email)  # Fill in the email field
    page.get_by_label("Password", exact=True).fill(PASSWORD)  # Fill in the password field

    page.get_by_role("button", name= "Log In", exact= True).click()
    expect(page.get_by_role("status")).to_have_text(f"Login successful. Welcome, {test_username}.", timeout= 15_000,)
    page.get_by_role("link", name= "Calculation history", exact= True).click()
    expect(page.get_by_text("No saved calculations.")).to_be_visible()
    page.get_by_role("link", name="Modify calculation history", exact=True).click()
    expect(page.get_by_role("button", name= "Add calculation", exact=True)).to_be_visible()  # Assert that the "Add calculation" button is visible

def enter_test_calculation(page, a: str, b: str, operation: str):
    """
    Enter the test data.

    This function fills in the operands and operation type,
    It is used to set up a test calculation for further testing.
    """
    page.get_by_label("First number").fill(str(a))  # Fill in the first number field
    page.get_by_label("Second number").fill(str(b))  # Fill in the second number field
    page.get_by_label("Operation").select_option(operation)  # Select the operation type

def test_lifecycle_of_calculation_history(page: Page):
    """
    Test the lifecycle of calculation history.

    This function tests the entire lifecycle of calculation history,
    including adding, modifying, and deleting calculations.
    """
    sign_in_user(page)  # Sign in a test user
    status = page.get_by_role("status")  # Get the status element for assertions
    enter_test_calculation(page, "10", "5", "divide")  # Enter a test calculation (10 divided by 5)
    page.get_by_role("button", name="Add calculation").click()
    expect(status).to_have_text("Calculation added.")  # Assert that the calculation was added successfully
    expect(page.get_by_role("cell", name="10 ÷ 5 = 2")).to_be_visible()  # Assert that the calculation result is visible in the history

    page.get_by_role("link", name= "Calculation history", exact=True).click()  # Navigate to the calculation history page
    expect(
        page.get_by_role("listitem").filter(has_text="divide of 10 and 5")
    ).to_be_visible()
    page.get_by_role("button", name="View Details", exact=True).click()
    expect(page.locator("#calculation-summary")).to_contain_text(
        "divide of 10 and 5 is 2."
    )
    page.get_by_role("link", name= "Modify calculation history").click()  # Click the "Modify calculation history" link
    page.get_by_role("button", name= "View calculation").click()  

    page.get_by_role("button", name= "Edit calculation").click()  # Click the "Edit calculation" button
    enter_test_calculation(page, "10", "2", "add")  
    page.get_by_role("button", name= "save changes").click()  # Click the "Update calculation" button    
    expect(status).to_have_text("Calculation updated.")  # Assert that the calculation was updated successfully
    expect(page.get_by_role("cell", name="10 + 2 = 12")).to_be_visible()  # Assert that the updated calculation result is visible in the history

    page.reload()  # Reload the page to ensure the changes are reflected
    page.get_by_role("button", name= "View calculation").click()  # Click the "View calculation" button to ensure the updated calculation is displayed
    expect(page.locator("#summary")).to_contain_text("10 + 2 = 12")  # Assert that the updated calculation summary is correct
    page.once("dialog", lambda dialog: dialog.accept())  # Set up a one-time event listener to accept the confirmation dialog
    page.get_by_role("button", name= "Delete calculation").click()  # Click the "Delete calculation" button to delete the calculation
    expect(status).to_have_text("Calculation deleted.")  # Assert that the calculation was deleted successfully
    page.reload()  # Reload the page to ensure the deletion is reflected
    expect(page.get_by_text("No saved calculations")).to_be_visible()  # Assert that the "No saved calculations" message is visible after deletion

def test_illegal_operations_and_server_response(page):
    """
    Test illegal operations and server response.

    This function tests the application's handling of illegal operations,
    such as division by zero, and verifies that the server responds with
    appropriate error messages.
    """
    sign_in_user(page)  # Sign in a test user
    status = page.get_by_role("status")  # Get the status element for assertions
    enter_test_calculation(page, "10", "0", "divide")  # Enter a test calculation that attempts to divide by zero
    page.get_by_role("button", name="Add calculation").click()  # Click the "Add calculation" button
    expect(status).to_have_text("Error: Cannot divide by zero.")  # Assert that the appropriate error message is displayed
    expect(page.get_by_text("No saved calculations")).to_be_visible()  # Assert that the "No saved calculations" message is visible after the failed operation

    def send_illegal_request(route):
        route.continue_(post_data = '{"a": 10, "b": 0, "type": "divide"}')  # Send an illegal request to the server with division by zero

    page.route(CALCULATIONS, send_illegal_request)  # Route the request to the calculations endpoint
    enter_test_calculation(page, "10", "5", "divide")  # Enter proper test data for a valid division operation
    with page.expect_response(
        lambda response: response.url == CALCULATIONS and response.request.method == "POST"  # Check that the response is from the calculations endpoint and is a POST request
    ) as invalid_response:
        page.get_by_role("button", name="Add calculation").click()  # Click the "Add calculation" button to trigger the illegal operation

    assert invalid_response.value.status == 400 # Assert that the server responds with a 400 Bad Request status for the illegal operation
    expect(status).to_contain_text("Cannot divide by zero")  # Assert that the appropriate error message is displayed after the illegal operation
    expect(page.get_by_text("No saved calculations")).to_be_visible()  # Assert that the "No saved calculations" message is visible after the failed operation

def test_anonymous_user_access(page):
    """
    Test anonymous user access.

    This function tests the application's handling of anonymous users,
    ensuring that they cannot access certain features and are prompted to log in.
    """
    page.goto(HISTORY)  # Navigate to the calculation history page
    expect(page.get_by_role("status")).to_have_text("Please login to see or modify your calculations.")  
    response = page.request.get(CALCULATIONS)  # Send a GET request to the calculation history endpoint
    assert response.status == 401  # Assert that the server responds with a 401 Unauthorized
    response = page.request.post(
        CALCULATIONS,
        data= {"a": 10, "b": 5, "type": "add"} 
    )
    assert response.status == 401
def test_data_can_only_be_accessed_by_its_owner(page):
    """
    Test that data can only be accessed by its owner.

    This function tests the application's access control mechanisms,
    ensuring that users cannot access or modify calculations that they do not own.
    """
    sign_in_user(page)  # Sign in a test user
    enter_test_calculation(page, "10", "5", "divide")  # Enter a test calculation
    with page.expect_response(CALCULATIONS) as owner_data:
        page.get_by_role("button", name="Add calculation").click()  # Click the "Add calculation" button to add the calculation
    assert owner_data.value.status == 201  # Assert that the server responds with a successful status for the owner's data
    item_url= f"{CALCULATIONS}/{owner_data.value.json()['id']}"  # Construct the URL for the specific calculation
    _, email = register_user(page)  # Register a new user to test access control
    login = page.request.post(f"{BASE_URL}/login", data={"email": email, "password": PASSWORD})  # Log in as the new user
    assert login.status == 200, login.text()  
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}  # Set the authorization header with the new user's access token

    browse= page.request.get(CALCULATIONS, headers=headers)  
    assert browse.status == 200
    assert browse.json() == []
    insertion_test_data = page.request.post(
        CALCULATIONS,
        headers= headers,
         data={"a": 8, "b": 3, "type": "multiply"},
    )
    assert insertion_test_data.status == 201, insertion_test_data.text()

    user_b_history = page.request.get(CALCULATIONS, headers= headers)
    assert user_b_history.status == 200
    assert [item["id"] for item in user_b_history.json()] == [insertion_test_data.json()["id"]]

    assert page.request.get(item_url, headers= headers).status == 404
    assert page.request.put(item_url, headers= headers, data= INPUTS).status == 404
    assert page.request.delete(item_url, headers= headers).status == 404
    
   