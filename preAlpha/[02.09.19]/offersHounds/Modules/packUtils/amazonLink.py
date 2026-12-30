import requests
import bitly_api
from urllib.parse import urlparse
from urllib.parse import urlunparse

def short(url, bitlyToken):
    b = bitly_api.Connection(access_token=bitlyToken)
    while True:
        try:
            cookedLink = b.shorten(url)['url']
            break
        except Exception:
            return(url)
    return(cookedLink)

def amazonLink(url, affiliate_tag, bitlyToken):
    newUrl = urlparse(url)
    if not newUrl.netloc:
        return None

    newUrl = urlunparse(newUrl[:4] + ('tag=%s' % affiliate_tag,) + newUrl[5:])
    response = requests.get(newUrl)
    status = response.status_code

    if status == 404:
        return short(url, bitlyToken)
    else:
        return short(newUrl, bitlyToken)
