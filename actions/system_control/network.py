import socket
import urllib.request
import psutil


def get_local_ip():

    try:
        hostname = socket.gethostname()

        ip = socket.gethostbyname(
            hostname
        )

        return f"Local IP: {ip}"

    except Exception as e:
        return f"Failed: {e}"


def get_public_ip():

    try:

        ip = urllib.request.urlopen(
            "https://api.ipify.org"
        ).read().decode()

        return f"Public IP: {ip}"

    except Exception as e:
        return f"Failed: {e}"


def internet_status():

    try:

        urllib.request.urlopen(
            "https://www.google.com",
            timeout=5
        )

        return "Internet connection is active."

    except Exception:
        return "No internet connection."


def network_stats():

    try:

        stats = psutil.net_io_counters()

        return (
            f"Sent: "
            f"{stats.bytes_sent // (1024*1024)} MB | "
            f"Received: "
            f"{stats.bytes_recv // (1024*1024)} MB"
        )

    except Exception as e:
        return f"Failed: {e}"


def handle_network(action, args):

    action = action.lower()

    if action == "local_ip":
        return get_local_ip()

    elif action == "public_ip":
        return get_public_ip()

    elif action == "status":
        return internet_status()

    elif action == "stats":
        return network_stats()

    return f"Unknown network action: {action}"