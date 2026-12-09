import asyncio
import requests

class APIRequestError(Exception): 
    pass

# Async wrapper for requests.get()
async def get(url: str, **kwargs) -> requests.Response:
    res = await asyncio.to_thread(requests.get, url, **kwargs)
    if res.status_code != 200:
        raise APIRequestError("API Request returned an invalid status code")
    return res