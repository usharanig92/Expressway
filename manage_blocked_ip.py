# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "requests",
#     "click",
# ]
# ///


import json

import click
import requests


@click.group()
@click.option(
    "--api_username", required=True, help="Expressway username with API access"
)
@click.option(
    "--api_password",
    required=True,
    help="Creds for the Expressway API username provided above",
)
@click.option(
    "--expe_hostname", required=True, help="Expressway E primary peer hostname"
)
@click.pass_context
def cli(ctx, api_username: str, api_password: str, expe_hostname: str):
    """Expressway IP management tool."""
    ctx.ensure_object(dict)
    ctx.obj["api_username"] = api_username
    ctx.obj["api_password"] = api_password
    ctx.obj["expe_hostname"] = expe_hostname


def fetch_blocked_ip_details(
    api_username: str, api_password: str, expe_hostname: str
) -> dict | None:
    """Helper function that actually fetches the data."""
    uri = f"https://{expe_hostname}/api/management/status/fail2banbannedaddress"
    response = requests.get(uri, auth=(api_username, api_password), verify=False)
    if response.status_code == 200:
        return json.loads(response.text)
    response.raise_for_status()
    return None


@cli.command()
@click.pass_context
def get_blocked(ctx) -> None:
    """Get details of all blocked IPs."""
    try:
        output = fetch_blocked_ip_details(
            ctx.obj["api_username"],
            ctx.obj["api_password"],
            ctx.obj["expe_hostname"],
        )
        if output:
            for resp in output:
                node = resp["peer"]
                blocked_ip = [record["banned_address"] for record in resp["records"]]
                print(f"node {node} has blocked_ips {blocked_ip}")
    except Exception as err:
        print(f"Unable to get the banned ip address details from Expressway {err}")
        raise


@cli.command()
@click.option("--ip_to_unblock", required=True, help="Enter the ip address to unblock")
@click.pass_context
def unblock(ctx, ip_to_unblock: str) -> None:
    """Unblock a specific IP address."""
    response = fetch_blocked_ip_details(
        ctx.obj["api_username"],
        ctx.obj["api_password"],
        ctx.obj["expe_hostname"],
    )
    if response:
        for blocked_resp in response:
            for record in blocked_resp["records"]:
                if ip_to_unblock in record["banned_address"]:
                    uri = f"https://{blocked_resp['peer']}/api/management/commands/fail2ban"
                    body = {
                        "uuid": record["uuid"],
                        "jail": record["jail"],
                        "command_state": "queued",
                        "command": "unbanip",
                        "argument": ip_to_unblock,
                    }
                    headers = {
                        "Content-Type": "application/x-www-form-urlencoded",
                        "X-CSRF-Header": "true",
                    }
                    try:
                        resp = requests.post(
                            url=uri,
                            data=body,
                            headers=headers,
                            auth=(ctx.obj["api_username"], ctx.obj["api_password"]),
                            timeout=30,
                            verify=False,
                        )
                        resp.raise_for_status()
                        print(f"Successfully queued unban for IP {ip_to_unblock}")
                    except Exception as err:
                        print(f"Received exception while unbanning the ip {err}")


if __name__ == "__main__":
    cli()
