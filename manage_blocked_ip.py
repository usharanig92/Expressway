#!/usr/local/bin/python3

import argparse
import json

import requests


def get_blocked_ip_details_from_expressway(
    api_username: str, api_password: str, expe_hostname: str
) -> dict | None:
    uri = f"https://{expe_hostname}/api/management/status/fail2banbannedaddress"
    try:
        response = requests.get(
            uri, auth=(api_username, api_password), verify=False
        )  # for production create secure connection
        if response.status_code == 200:
            output = json.loads(response.text)
            return output
        else:
            response.raise_for_status()
    except Exception as err:
        print(f"Unable to get the banned ip address details from Expressway {err}")
        raise


def unblock_ip_from_expressway(
    api_username: str, api_password: str, expe_hostname: str, ip_to_unblock: str
) -> None:
    response = get_blocked_ip_details_from_expressway(
        api_username, api_password, expe_hostname
    )  # Retrieves the details of all blocked ips
    if response:
        for resp in response:
            blocked_records = resp["records"]
            for record in blocked_records:
                if ip_to_unblock in record["banned_address"]:
                    uri = f"https://{resp['peer']}/api/management/commands/fail2ban"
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
                        response = requests.post(
                            url=uri,
                            data=body,
                            headers=headers,
                            auth=(api_username, api_password),
                            timeout=30,
                            verify=False,  # SSL verification, set to true for Prod.
                        )
                        response.raise_for_status()
                        result = response.json()
                        print(f"Successfully queued unban for IP {ip_to_unblock}")
                        print(result)
                    except Exception as err:
                        print(f"Received exception while unbanning the ip {err}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ip", type=str, help="Enter the ip address to unblock")
    parser.add_argument(
        "--username",
        type=str,
        help="Expressway username with API access",
    )
    parser.add_argument(
        "--password",
        type=str,
        help="Creds for the Expressway API username provided above",
    )
    parser.add_argument(
        "--expe_hostname",
        type=str,
        help="Expressway E primary peer hostname",
    )
    args = parser.parse_args()
    unblock_ip_from_expressway(
        args.username, args.password, args.expe_hostname, args.ip
    )


if __name__ == "__main__":
    main()
