import os, json, requests, time
# from config import *

def exchange_code_for_tokens(code: str, subdomain, client_id, client_secret, redirect_uri) -> dict:
    """Одноразовый обмен authorization_code → access/refresh"""
    url = f"https://{subdomain}.amocrm.ru/oauth2/access_token"
    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
    }
    r = requests.post(url, json=payload, timeout=10)        # кинет исключение, если не 2xx
    return r.json()

def refresh_tokens(refresh_token: str, subdomain, client_id, client_secret, redirect_uri) -> dict:
    """Получение новой пары токенов"""
    url = f"https://{subdomain}.amocrm.ru/oauth2/access_token"
    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "redirect_uri": redirect_uri,
    }
    r = requests.post(url, json=payload, timeout=10)
    r.raise_for_status()
    return r.json()

if __name__ == "__main__":
    print(refresh_tokens(
        REFRESH_TOKEN,
        SUBDOMAIN,
        CLIENT_ID,
        CLIENT_SECRET,
        REDIRECT_URI
    ))
    # print(exchange_code_for_tokens(
    #     "def50200f32c51c464922c012619e75b89a4a05de200f18abc88f60fbc30d5cb0d868af42c2ad4d7430a391c9c412ea84fd3f9465a64de62d3b3fd3dbf9b40c563e1e382b6edf5a9020b70d17a273cb39757c81c51ce6db55f70147803e7d7d492524412cff42a1b82bba71882cdb3dcf15245c8d9e8ea29006d4cdb05ed9336ab729c0ae8e04089b3c64c6420a9f709842e1f51a32d31e1dbcf7743c8744f6372f08138b36e2120af6e1cf07c9a45fc3fc18fd68a17c3cbea8eeba5ddfe9b4fece649de659c51466b14b51b14faa0c36e2f6e2b411d65ddb92ec22982b1685ec2a08201faf69c6d8cd9152b21db8d70c824cfd9e2b876487bd4abacaf32f6b0b132421fde9423333ec1ac265823fe9b92aa2c817b61bda3e1aee7c13125dad76fa5413cec6311d01abe6d3701166a106dea2bfeda259f0319d9ba098cdd034485c2a6f5409dec465f88cc7713e76cecc8ff8427a87adab111793c16c6f6572b6960a14b512f8c6120c666c0009ffbb9c2da1075dc67cbec04218e897bbb1f61936e7478ba6eacff8846d839f2ea58fa0d677b0d7cfd15c9047e7ff915022ae0e72cb1febe7a5b3db463eb42c94f1c4e0778ffdc0df8f65df61a08b2b5e3631ad2d25dddc2a37fcdfec230505848dafdb55ff89a283ed13cea1e3523c136d9ff1330427d",
    #     SUBDOMAIN,
    #     CLIENT_ID,
    #     CLIENT_SECRET,
    #     REDIRECT_URI
    # ))