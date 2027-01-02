"""Inputs must not reach other device commands or other URLs."""

from unittest import mock

import pytest

from netops_mcp_server import ios_xe_tools, netbox_tools


@pytest.fixture
def connect(monkeypatch):
    monkeypatch.setattr(ios_xe_tools, "IOS_XE_USERNAME", "u")
    monkeypatch.setattr(ios_xe_tools, "IOS_XE_PASSWORD", "p")
    with mock.patch.object(ios_xe_tools, "ConnectHandler") as handler:
        yield handler


@pytest.mark.parametrize("command", [
    "show version",
    "  show ip interface brief  ",
    "SHOW ip route",
    "show running-config",
    "show running-config | section ^router bgp",
    "show ip interface brief | i up|down",
    "show interfaces | include line protocol|te1/0/1",
])
def test_show_commands_reach_the_device(connect, command):
    send = connect.return_value.__enter__.return_value.send_command
    send.return_value = "output"
    assert ios_xe_tools.show_command(command, "192.0.2.1") == "output"
    send.assert_called_once_with(command.strip())


@pytest.mark.parametrize("command", [
    "",
    "show",
    "reload",
    "write erase",
    "showreload",
    "do show version",
    "configure terminal\nhostname X\nend",
    "show version\nreload",
    "show version\rreload",
    "show version\x03reload",
    "show version\u010areload",  # not ASCII; its second UTF-8 byte is a line feed on 7-bit terminals
    "show running-config | redirect tftp://192.0.2.1/x",
    "show running-config | red flash:x",
    "show running-config | tee flash:x",
    "show running-config |append flash:x",
    "show running-config | include a | redirect flash:x",
    "show running-config |",
    "show running-config > flash:x",
])
def test_other_commands_are_refused_before_connecting(connect, command):
    assert ios_xe_tools.show_command(command, "192.0.2.1").startswith("Error: ")
    connect.assert_not_called()


def test_normal_netbox_endpoints_work():
    client = netbox_tools.NetBoxClient("https://netbox.invalid/netbox", "t")
    assert client._url("dcim/sites") == "https://netbox.invalid/netbox/api/dcim/sites/"
    assert client._url("/ipam/ip-addresses/", 7) == "https://netbox.invalid/netbox/api/ipam/ip-addresses/7/"


@pytest.mark.parametrize("endpoint", [
    "../login",
    "../../otherapp/admin",
    "dcim/../../login",
    "%2e%2e/login",
    "dcim/sites?x=1",
    "dcim/sites#x",
    "dcim\\sites",
    "dcim//sites",
    "dcim/sites\n",
    "",
])
def test_netbox_search_refuses_bad_endpoints_without_a_request(monkeypatch, endpoint):
    monkeypatch.setattr(netbox_tools, "_client", netbox_tools.NetBoxClient("https://netbox.invalid", "t"))
    with mock.patch("requests.Session.request") as request:
        result = netbox_tools.search_objects(endpoint, "x")
    request.assert_not_called()
    assert result["success"] is False
