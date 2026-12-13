import os
import shutil
import socket
import subprocess
import time
from pathlib import Path
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client


def _wait_until_ready(process, log: Path, port: int, timeout_s: float = 12.0) -> None:
    ready = f"Server is running on http://localhost:{port}".encode()
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(
                f"Server exited with code {process.returncode}\n{log.read_text()}"
            )
        if ready in log.read_bytes():
            return
        time.sleep(0.1)
    raise RuntimeError(f"Server did not start within {timeout_s}s\n{log.read_text()}")


@pytest.fixture(scope="module")
def server_for_tests(tmp_path_factory):
    server_url = os.getenv("SERVER_URL")
    if server_url:
        yield server_url
        return

    java = shutil.which("java")
    if java is None:
        pytest.fail("Java 21 is required")
    jar = Path(__file__).resolve().parents[4] / "server" / "HomeTask04Java.jar"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    workdir = tmp_path_factory.mktemp("accounts")
    log = workdir / "server.log"
    with log.open("w") as output, subprocess.Popen(
        [java, "-jar", str(jar), str(port)],
        cwd=workdir,
        stdout=output,
        stdin=subprocess.PIPE,
        text=True,
    ) as process:
        try:
            _wait_until_ready(process, log, port)
            yield f"http://127.0.0.1:{port}"
        finally:
            try:
                process.communicate("stop\n", timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


class TestServerClientSystem:
    def test_client_register_success(self, server_for_tests):
        client = Client(server_for_tests, None)
        login = f"register_{uuid4().hex}"

        account = client.register(login, "somePassword")

        assert account is not None
        assert type(account.active_session) is int
        assert client.logout(account)

    def test_client_login_success(self, server_for_tests):
        client = Client(server_for_tests, None)
        login = f"relogin_{uuid4().hex}"
        account = client.register(login, "somePassword")
        assert client.logout(account)

        account = client.login(login, "somePassword")

        assert account is not None
        assert type(account.active_session) is int
        assert client.logout(account)

    def test_balance_after_deposit_and_withdraw(self, server_for_tests):
        client = Client(server_for_tests, None)
        account = client.register(f"balance_{uuid4().hex}", "somePassword")
        try:
            start = client.get_balance(account)
            assert client.deposit(account, 25.5) == start + 25.5
            assert client.withdraw(account, 10.0) == start + 15.5
            assert client.get_balance(account) == start + 15.5
        finally:
            client.logout(account)
