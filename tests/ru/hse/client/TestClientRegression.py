from unittest.mock import Mock, create_autospec, patch

import icmplib
import pytest
import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client


@pytest.mark.parametrize(
    "value, payload",
    [
        (
            1234567890123,
            "rO0ABXNyAA5qYXZhLmxhbmcuTG9uZzuL5JDMjyPfAgABSgAFdmFsdWV4cgAQamF2"
            "YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHAAAAEfcfsEyw==",
        ),
        (
            42.25,
            "rO0ABXNyABBqYXZhLmxhbmcuRG91YmxlgLPCSilr+wQCAAFEAAV2YWx1ZXhyABBq"
            "YXZhLmxhbmcuTnVtYmVyhqyVHQuU4IsCAAB4cEBFIAAAAAAA",
        ),
    ],
)
def test_java_number(value, payload):
    wire = f"0|2|{payload}"
    assert OperationResponse.from_string(wire).body == value
    assert (
        OperationResponse(OperationResponse.SUCCEED, value).to_result_string() == wire
    )


def test_nested_response_preserves_separators():
    wire = "4|3|5|1|one|two"
    response = OperationResponse.from_string(wire)
    assert response.body.body == "one|two"
    assert response.to_result_string() == wire
    assert str(response.body) == "UNDEFINED ERROR[one|two]"


@pytest.mark.parametrize("wire", ["", "-1", "x", "0|1", "0|2|???", "0|9|unknown"])
def test_malformed_response(wire):
    response = OperationResponse.from_string(wire)
    assert response.code == OperationResponse.UNDEFINED_ERROR
    assert response.body == wire


def test_zero_session():
    auth = create_autospec(IAuthorizationSource)
    auth.register.return_value = OperationResponse(OperationResponse.SUCCEED, 0)
    auth.logout.return_value = OperationResponse(OperationResponse.SUCCEED)
    client = Client(auth, create_autospec(IAccountDataSource))

    account = client.register("user", "sample")
    auth.register.assert_called_once_with("user", "encoded_sample")
    assert account.active_session == 0
    assert client.logout(account)
    auth.logout.assert_called_once_with("user", 0)


@pytest.mark.parametrize("body", [None, False, "0", 1.5])
def test_invalid_session_is_not_cached(body):
    auth = create_autospec(IAuthorizationSource)
    auth.login.return_value = OperationResponse(OperationResponse.SUCCEED, body)
    client = Client(auth, create_autospec(IAccountDataSource))
    assert client.login("user", "sample") is None
    manager = client.get_account_manager()
    assert (
        manager.get_exceptions()[0].response.code
        == OperationResponse.INCORRECT_RESPONSE
    )
    assert not manager.active_accounts


def test_repeated_initialization():
    auth = create_autospec(IAuthorizationSource)
    storage = create_autospec(IAccountDataSource)
    manager = Client(auth, storage).get_account_manager()
    with pytest.raises(OperationException) as error:
        manager.init(auth, storage)
    assert error.value.response.code == OperationResponse.ALREADY_INITIATED


@pytest.mark.parametrize("operation", ["withdraw", "deposit"])
def test_payment_request(operation):
    api = ApiClient("https://example.test/")
    with patch.object(requests, "post", return_value=Mock(text="0")) as post:
        result = getattr(api, operation)("user", 0, 3.5)
    assert result.code == OperationResponse.SUCCEED
    post.assert_called_once_with(
        f"https://example.test/account/{operation}",
        json={"login": "user", "session": 0, "amount": 3.5},
        timeout=5,
    )


def test_request_timeout():
    api = ApiClient("https://example.test")
    with patch.object(requests, "post", side_effect=requests.Timeout):
        response = api.get_balance("user", 0)
    assert response.code == OperationResponse.CONNECTION_ERROR


def test_ping_arguments():
    api = ApiClient("https://example.test")
    with patch.object(icmplib, "ping", return_value=Mock(is_alive=True)) as ping:
        assert api.ping("example.test", 3)
    ping.assert_called_once_with("example.test", count=3, timeout=2, privileged=False)
