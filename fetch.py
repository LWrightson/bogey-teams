"""Download one file safely. Used by build.py and cups.py."""
import http.client
import time
import urllib.error
import urllib.request

ATTEMPTS = 3


def read(url, wait):
    """The body at url. Dropped connections and server errors are tried again; a 404 is not."""
    request = urllib.request.Request(url, headers={"User-Agent": "bogey-teams"})
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except (OSError, http.client.HTTPException) as error:
            refused = isinstance(error, urllib.error.HTTPError) and error.code < 500
            if refused or attempt == ATTEMPTS:
                raise
            time.sleep(wait * attempt)


def save(url, path, check=None, wait=2):
    """Save url to path. check(body) says whether it is the kind of file expected.

    The file appears only once it is complete, because files already present are not fetched again.
    """
    body = read(url, wait)
    if check and not check(body):
        raise ValueError(f"{url} did not return the expected file")
    part = path.with_name(path.name + ".part")
    part.write_bytes(body)
    part.replace(path)
