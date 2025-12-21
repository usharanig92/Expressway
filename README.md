# Expressway Blocked IP Management Using Python

## Use Case
Cisco Expressway provides secure mobile remote access solution to connect users from public network to the enterprise voice and video communications infrastructure. These servers has a intrusion protection system to scan logs for malicious patterns and automatically blocks the IP address that exhibits brute force or unauthorized traffic. This script will help to programmatically unblock the IP address from expressway using API.

## Usage

```git
git clone https://github.com/usharanig92/Expressway.git
```
Navigate to a cloned repo and run the script using uv module. uv module will install the required libraries during the script run. In the production deployment, the expressway API username and password should be passed through the secure credential retrieval method available in your organization. For a demo, here we are passing all the required parameters in the argparse. Please make sure the expressway_api_username is created and the password is same on all the peers. This will let the script query the peers and unblock the ip address.

```python
$ uv run manage_blocked_ip.py --h
usage: manage_blocked_ip.py [-h] [--ip IP] [--username USERNAME] [--password PASSWORD] [--expe_hostname EXPE_HOSTNAME]

options:
  -h, --help            show this help message and exit
  --ip IP               Enter the ip address to unblock
  --username USERNAME   Expressway username with API access
  --password PASSWORD   Creds for the Expressway API username provided above
  --expe_hostname EXPE_HOSTNAME
                        Expressway E primary peer hostname
'''


