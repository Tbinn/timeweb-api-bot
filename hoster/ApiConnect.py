import time
import os

import typing
import sys

import builtins
builtins.Dict = typing.Dict
builtins.List = typing.List
builtins.Any = typing.Any

import timeweb_cloud_api
from timeweb_cloud_api.rest import ApiException

from config import API_KEY

def ApiInstance():
    configuration = timeweb_cloud_api.Configuration(
        access_token = API_KEY
        )
    try:
        api_instance = timeweb_cloud_api.ApiClient(configuration)
    except Exception as e:
        print("Exception when calling VPCApi->get_vpc: %s\n" % e)
        raise e
    return api_instance
