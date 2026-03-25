import xml.etree.ElementTree as ET
from typing import Any

import httpx
from authlib.integrations.httpx_client import AsyncOAuth1Client

BASE_URL = "https://api.tripit.com/v1"


class TripItClient:
    def __init__(self, credentials: dict):
        auth_type = credentials.get("auth_type", "oauth")
        if auth_type == "basic":
            self._client = httpx.AsyncClient(
                auth=(credentials["username"], credentials["password"]),
            )
        else:
            self._client = AsyncOAuth1Client(
                client_id=credentials["consumer_key"],
                client_secret=credentials["consumer_secret"],
                token=credentials["access_token"],
                token_secret=credentials["access_token_secret"],
            )

    def _dict_to_xml(self, data: dict, object_type: str) -> str:
        root = ET.Element("Request")
        obj_elem = ET.SubElement(root, object_type)
        self._build_xml(obj_elem, data)
        return ET.tostring(root, encoding="unicode")

    def _build_xml(self, parent: ET.Element, data: dict | list | Any):
        if isinstance(data, dict):
            for key, value in data.items():
                child = ET.SubElement(parent, key)
                if isinstance(value, dict):
                    self._build_xml(child, value)
                elif isinstance(value, list):
                    # For lists, create multiple elements with the same tag
                    parent.remove(child)
                    for item in value:
                        list_child = ET.SubElement(parent, key)
                        if isinstance(item, dict):
                            self._build_xml(list_child, item)
                        else:
                            list_child.text = str(item)
                else:
                    child.text = str(value) if value is not None else ""

    async def get_object(self, object_type: str, object_id: int, filter_params: dict | None = None) -> dict:
        url = f"{BASE_URL}/get/{object_type}/id/{object_id}/format/json"
        try:
            resp = await self._client.get(url, params=filter_params)
            if resp.status_code != 200:
                return {"error": f"HTTP {resp.status_code}", "detail": resp.text}
            return resp.json()
        except Exception as e:
            return {"error": str(type(e).__name__), "detail": str(e)}

    async def list_objects(self, object_type: str, filter_params: dict | None = None) -> dict:
        url = f"{BASE_URL}/list/{object_type}/format/json"
        try:
            resp = await self._client.get(url, params=filter_params)
            if resp.status_code != 200:
                return {"error": f"HTTP {resp.status_code}", "detail": resp.text}
            return resp.json()
        except Exception as e:
            return {"error": str(type(e).__name__), "detail": str(e)}

    async def create_object(self, object_type: str, data: dict) -> dict:
        url = f"{BASE_URL}/create/{object_type}/format/json"
        xml_body = self._dict_to_xml(data, object_type)
        try:
            resp = await self._client.post(url, data={"xml": xml_body})
            if resp.status_code != 200:
                return {"error": f"HTTP {resp.status_code}", "detail": resp.text}
            return resp.json()
        except Exception as e:
            return {"error": str(type(e).__name__), "detail": str(e)}

    async def replace_object(self, object_type: str, object_id: int, data: dict) -> dict:
        url = f"{BASE_URL}/replace/{object_type}/id/{object_id}/format/json"
        xml_body = self._dict_to_xml(data, object_type)
        try:
            resp = await self._client.post(url, data={"xml": xml_body})
            if resp.status_code != 200:
                return {"error": f"HTTP {resp.status_code}", "detail": resp.text}
            return resp.json()
        except Exception as e:
            return {"error": str(type(e).__name__), "detail": str(e)}

    async def delete_object(self, object_type: str, object_id: int) -> dict:
        url = f"{BASE_URL}/delete/{object_type}/id/{object_id}/format/json"
        try:
            resp = await self._client.get(url)
            if resp.status_code != 200:
                return {"error": f"HTTP {resp.status_code}", "detail": resp.text}
            return resp.json()
        except Exception as e:
            return {"error": str(type(e).__name__), "detail": str(e)}

    async def close(self):
        await self._client.aclose()
