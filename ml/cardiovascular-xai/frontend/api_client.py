"""Centralized HTTP client for the CardioXAI Express backend."""

import os
from urllib.parse import urljoin

import requests


API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:3000/api").rstrip("/")


class APIError(Exception):
    """Raised when a backend request fails or returns an unusable response."""


def api_request(method, endpoint, token=None, data=None, params=None):
    """Send a JSON request to Express and normalize backend errors."""
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    url = f"{API_URL}/{endpoint.lstrip('/')}"

    try:
        response = requests.request(
            method=method.upper(),
            url=url,
            headers=headers,
            json=data,
            params=params,
            timeout=60,
        )
    except requests.exceptions.ConnectionError as exc:
        raise APIError(
            "Cannot connect to the Express backend. Check that the backend server is running."
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise APIError("The backend request timed out. Please try again.") from exc
    except requests.exceptions.RequestException as exc:
        raise APIError(f"Unable to complete the backend request: {exc}") from exc

    try:
        result = response.json()
    except ValueError:
        result = None

    if not response.ok:
        message = None
        if isinstance(result, dict):
            message = result.get("message") or result.get("error")
        if not message:
            message = f"Backend request failed (HTTP {response.status_code})."
        raise APIError(str(message))

    if result is None:
        raise APIError("The backend returned a successful status but no valid JSON response.")

    if not isinstance(result, (dict, list)):
        raise APIError("The backend returned an unexpected response format.")

    return result


# Authentication
def login(email, password):
    return api_request("POST", "/auth/login", data={"email": email, "password": password})


def register(name, email, password):
    return api_request(
        "POST",
        "/auth/register",
        data={"name": name, "email": email, "password": password},
    )


# Predictions
def submit_prediction(input_data, token):
    return api_request("POST", "/predictions", token=token, data=input_data)


def get_prediction_history(token, page=1, limit=10):
    return api_request(
        "GET",
        "/predictions/history",
        token=token,
        params={"page": page, "limit": limit},
    )


def get_prediction_details(prediction_id, token):
    return api_request("GET", f"/predictions/{prediction_id}", token=token)


# User profile endpoints retained for future profile-page integration.
def get_profile(token):
    return api_request("GET", "/users/profile", token=token)


def update_profile(token, data):
    return api_request("PATCH", "/users/profile", token=token, data=data)


def change_password(token, current_password, new_password):
    return api_request(
        "PATCH",
        "/users/profile/password",
        token=token,
        data={"currentPassword": current_password, "newPassword": new_password},
    )