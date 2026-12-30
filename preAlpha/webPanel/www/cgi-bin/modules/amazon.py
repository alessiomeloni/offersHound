def getTimeStamp():
    import datetime
    t = datetime.datetime.utcnow()
    timeStamp = t.strftime('%Y-%m-%dT%H:%M:%SZ')
    return timeStamp

def getURL(Endpoint, uri, SecretAccessKeyId, params):
    import base64
    import hmac, hashlib
    import urllib.parse as urllib

    pairs=[]
    for param in params:
        pairs.append(urllib.quote(str(param[0])) + "=" + urllib.quote(str(param[1])))
    canonicalQueryString = "&".join(pairs)

    stringToSign = ("GET\n" + Endpoint + "\n" + uri + "\n" + canonicalQueryString).encode('utf-8')
    signature = base64.b64encode(hmac.new(SecretAccessKeyId.encode('utf-8'), stringToSign, hashlib.sha256).digest())
    requestUrl = 'https://' + Endpoint + uri + '?' + canonicalQueryString + '&Signature=' + urllib.quote(signature)
    return requestUrl

def getResponse(URL):
    """
    import urllib.request as urllib
    results = urllib.urlopen(URL)
    return results.read().decode()
    """
    import urllib3
    http = urllib3.PoolManager()
    results = http.request('GET', URL)
    return results.data

class easyAmazonApi():
    """
    docstring for easyAmazonApi.
    Endpoint,
    AWSAccessKeyId,
    SecretAccessKeyId,
    AssociateTag,
    SearchIndex,
    Operation,
    ResponseGroup
    """
    
    def __init__(self, Endpoint, AWSAccessKeyId, SecretAccessKeyId, AssociateTag, SearchIndex, Operation, ResponseGroup):
        self.ResponseGroup = ResponseGroup
        self.Operation = Operation
        self.Endpoint = Endpoint
        self.AWSAccessKeyId = AWSAccessKeyId
        self.AssociateTag = AssociateTag
        self.SearchIndex = SearchIndex
        self.SecretAccessKeyId = SecretAccessKeyId
        self.Service = "AWSECommerceService"

    def start(self, Keywords, ItemPage):
        uri="/onca/xml"
        params={
                  "Service": self.Service,
                  "Operation":  self.Operation,
                  "AWSAccessKeyId":  self.AWSAccessKeyId,
                  "AssociateTag": self.AssociateTag,
                  "SearchIndex": self.SearchIndex,
                  "Keywords": Keywords,
                  "ResponseGroup": self.ResponseGroup,
                  "ItemPage": ItemPage,
                  "Timestamp": getTimeStamp()
        }
        params=sorted(params.items())
        URL = getURL(self.Endpoint, uri, self.SecretAccessKeyId, params)

        return getResponse(URL)
