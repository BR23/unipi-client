import json
import os

import requests

UNIPI_HOST = os.environ.get("UNIPI_HOST", "pi001")
UNIPI_RELAIS_TYPE = os.environ.get("UNIPI_RELAIS_TYPE", "do")



def status(*, host: str=UNIPI_HOST, dev_type: str=UNIPI_RELAIS_TYPE, circuit: str):
    url = f"http://{host}/json/{dev_type}/{circuit}"
    return requests.get(url=url).json()


def set(*, host: str=UNIPI_HOST, dev_type: str=UNIPI_RELAIS_TYPE, circuit: str, value: bool):
    url = f"http://{host}/json/{dev_type}/{circuit}"
    data = {'value': str(int(value))}
    return requests.post(url=url, data=json.dumps(data)).json()

def on(*, host: str=UNIPI_HOST, dev_type: str=UNIPI_RELAIS_TYPE, circuit: str):
    return set(host=host, dev_type=dev_type, circuit=circuit, value=True)

def off(*, host: str=UNIPI_HOST, dev_type: str=UNIPI_RELAIS_TYPE, circuit: str):
    return set(host=host, dev_type=dev_type, circuit=circuit, value=False)

