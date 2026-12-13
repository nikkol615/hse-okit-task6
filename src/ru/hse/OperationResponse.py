from __future__ import annotations

import base64
from typing import Any, ClassVar

from javaobj import JavaClass, JavaObject, JavaString, dumps, loads
from javaobj.constants import ClassDescFlags


class _JavaNumber(JavaObject):
    value: int | float


def _number_class(name: str, uid: int) -> JavaClass:
    descriptor = JavaClass()
    descriptor.name = f"java.lang.{name}"
    descriptor.serialVersionUID = uid
    descriptor.flags = ClassDescFlags.SC_SERIALIZABLE
    return descriptor


def _encode_number(value: int | float) -> str:
    if type(value) is int:
        descriptor = _number_class("Long", 4290774380558885855)
        field = "J"
    elif isinstance(value, float):
        descriptor = _number_class("Double", -9172774392245257468)
        field = "D"
    else:
        raise TypeError("Expected a session number or balance")
    descriptor.superclass = _number_class("Number", -8742448824652078965)
    descriptor.fields_names = ["value"]
    descriptor.fields_types = [JavaString(field)]
    obj = _JavaNumber()
    obj.classdesc = descriptor
    obj.value = value
    return base64.b64encode(dumps(obj)).decode("ascii")


def _decode_number(payload: str) -> int | float:
    data = base64.b64decode(payload, validate=True)
    try:
        number = loads(data)
    except Exception as exc:
        raise ValueError("Invalid Java number") from exc
    if not isinstance(number, JavaObject):
        raise ValueError("Expected a Java object")
    descriptor = number.get_class()
    value = getattr(number, "value", None)
    if descriptor is None or descriptor.name not in (
        "java.lang.Long",
        "java.lang.Integer",
        "java.lang.Double",
    ):
        raise ValueError("Unexpected Java object")
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError("Missing number")
    return value


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    NOT_LOGGED_RESPONSE: ClassVar[OperationResponse]
    INCORRECT_SESSION_RESPONSE: ClassVar[OperationResponse]
    ALREADY_INITIATED_RESPONSE: ClassVar[OperationResponse]
    NULL_ARGUMENT_EXCEPTION: ClassVar[OperationResponse]
    CONNECTION_ERROR_RESPONSE: ClassVar[OperationResponse]

    def __init__(self, code: int, body: Any = None):
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        if self.body is None:
            return str(self.code)
        if isinstance(self.body, OperationResponse):
            return f"{self.code}|3|{self.body.to_result_string()}"
        if isinstance(self.body, str):
            return f"{self.code}|1|{self.body}"
        return f"{self.code}|2|{_encode_number(self.body)}"

    @classmethod
    def from_string(cls, string: str) -> OperationResponse:
        parts = string.split("|", 2)
        try:
            code = int(parts[0])
            if code < 0:
                return cls(cls.UNDEFINED_ERROR, string)
            if len(parts) == 1:
                return cls(code)
            _, mode, payload = parts
            return cls(code, cls._parse_body(mode, payload))
        except (ValueError, RecursionError):
            return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _parse_body(
        cls, mode: str, payload: str
    ) -> str | int | float | OperationResponse:
        if mode == "1":
            return payload
        if mode == "2":
            return _decode_number(payload)
        if mode == "3":
            return cls.from_string(payload)
        raise ValueError("Unknown response mode")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            return f"{message}[{self.body}]"
        return message


OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
