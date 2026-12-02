from dotenv import load_dotenv

load_dotenv()

import os
import pytest

from clients.booking_client import Booking


#Create http client for API tests
@pytest.fixture(scope="session")
def api(playwright):
    ctx = playwright.request.new_context(
    base_url=os.getenv("API_URL", "https://restful-booker.herokuapp.com"),
    #extra_http_headers={ "Accept": "application/json", "Content-Type": "application/json",},
    )

    yield ctx
    ctx.dispose()

@pytest.fixture(scope="session")
def token(api):
    r = api.post("/auth", data={
        "username": os.environ["API_USER"],
        "password": os.environ["API_PASSWORD"],})
    body = r.json()
    assert "token" in body, f"Failed to authenticate: {body}"
    return body["token"]

@pytest.fixture
def booking_client(api) -> Booking:
    return Booking(api)


@pytest.fixture
def created_booking(booking_client, booking_payload):
    booking = booking_client.create_booking(booking_payload)
    booking_id = booking.json()["bookingid"]
    yield booking_id
    #Teardown: delete the booking after the test
    booking_client.delete_booking(booking_id=booking_id, token=os.environ["API_PASSWORD"])



@pytest.fixture
def booking_payload() -> dict:
    return {
        "firstname": "Ana",
        "lastname": "Popescu",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-12-01", "checkout": "2026-12-05"},
        "additionalneeds": "Breakfast",
    }
def updated_booking_payload() -> dict:
    return {
        "firstname": "Ana",
        "lastname": "Popescu",
    }
