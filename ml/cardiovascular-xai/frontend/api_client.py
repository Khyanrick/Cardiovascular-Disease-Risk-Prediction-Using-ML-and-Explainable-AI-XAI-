'''This module will centralize all communication with Express. 
We'll reuse it for login, registration, predictions, history and profile management.'''


import os
import requests


API_URL = os.getenv(
    "BACKEND_API_URL",
    "http://127.0.0.1:3000/api"
)


class APIError(Exception):
    """Raised when the backend returns an API error."""
    pass


def api_request(method, endpoint, token=None, data=None, params=None):
    """
    Send an HTTP request to the Express backend.
    """

    headers = {
        "Content-Type": "application/json"
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method=method,
            url=f"{API_URL}{endpoint}",
            headers=headers,
            json=data,
            params=params,
            timeout=60
        )

        try:
            result = response.json()
        except ValueError:
            result = {
                "success": False,
                "message": "Backend returned an invalid response."
            }

        if not response.ok:
            message = result.get(
                "message",
                f"Backend request failed: HTTP {response.status_code}"
            )
            raise APIError(message)

        return result

    except requests.exceptions.ConnectionError:
        raise APIError(
            "Cannot connect to the backend. "
            "Make sure the Express server is running."
        )

    except requests.exceptions.Timeout:
        raise APIError(
            "The backend request timed out. Please try again."
        )


# -------------------------------
# AUTHENTICATION
# -------------------------------

def login(email, password):
    return api_request(
        "POST",
        "/auth/login",
        data={
            "email": email,
            "password": password
        }
    )


def register(name, email, password):
    return api_request(
        "POST",
        "/auth/register",
        data={
            "name": name,
            "email": email,
            "password": password
        }
    )


# -------------------------------
# PREDICTIONS
# -------------------------------

def submit_prediction(input_data, token):
    return api_request(
        "POST",
        "/predictions",
        token=token,
        data=input_data
    )


def get_prediction_history(token, page=1, limit=10):
    return api_request(
        "GET",
        "/predictions/history",
        token=token,
        params={
            "page": page,
            "limit": limit
        }
    )


def get_prediction_details(prediction_id, token):
    return api_request(
        "GET",
        f"/predictions/{prediction_id}",
        token=token
    )


# -------------------------------
# USER PROFILE
# -------------------------------

def get_profile(token):
    return api_request(
        "GET",
        "/users/profile",
        token=token
    )


def update_profile(token, data):
    return api_request(
        "PATCH",
        "/users/profile",
        token=token,
        data=data
    )


def change_password(token, current_password, new_password):
    return api_request(
        "PATCH",
        "/users/profile/password",
        token=token,
        data={
            "currentPassword": current_password,
            "newPassword": new_password
        }
    )
