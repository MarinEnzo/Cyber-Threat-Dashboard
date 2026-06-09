# ============================================================
#  src/api_client.py
#  Responsabilidade: fazer as chamadas HTTP para as APIs
#  externas e retornar os dados de forma estruturada.
#
#  APIs utilizadas (todas gratuitas, sem autenticação):
#    - ip-api.com   → geolocalização e ISP de IPs
#    - rdap.org     → informações públicas de domínios
# ============================================================

import requests

# Tempo máximo de espera por resposta da API (segundos)
REQUEST_TIMEOUT = 8


def lookup_ip(ip: str) -> dict:
    """
    Consulta informações de geolocalização de um endereço IP
    usando a API gratuita ip-api.com.

    Documentação: http://ip-api.com/docs/api:json

    Retorna um dicionário com:
      success  → True se a consulta funcionou
      data     → dicionário com os campos do IP
      error    → mensagem de erro (se houver)
    """
    url = f"http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,regionName,city,zip,lat,lon,isp,org,as,query"

    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()  # Lança exceção para status 4xx/5xx
        data = response.json()

        if data.get("status") == "fail":
            return {
                "success": False,
                "error": f"API retornou erro: {data.get('message', 'IP inválido ou reservado')}",
                "data": {}
            }

        return {
            "success": True,
            "error": "",
            "data": {
                "ip":          data.get("query", ip),
                "country":     data.get("country", "—"),
                "countryCode": data.get("countryCode", "—"),
                "region":      data.get("regionName", "—"),
                "city":        data.get("city", "—"),
                "zip":         data.get("zip", "—"),
                "lat":         data.get("lat", 0.0),
                "lon":         data.get("lon", 0.0),
                "isp":         data.get("isp", "—"),
                "org":         data.get("org", "—"),
                "asn":         data.get("as", "—"),
            }
        }

    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": "Sem conexão com a internet. Verifique sua rede.",
            "data": {}
        }
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "A API demorou demais para responder. Tente novamente.",
            "data": {}
        }
    except requests.exceptions.HTTPError as e:
        return {
            "success": False,
            "error": f"Erro HTTP: {e}",
            "data": {}
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Erro inesperado: {e}",
            "data": {}
        }


def lookup_domain(domain: str) -> dict:
    """
    Consulta informações públicas de um domínio usando a API RDAP.

    RDAP (Registration Data Access Protocol) é o sucessor do WHOIS,
    mantido pela IANA. Retorna dados de registro de domínios.

    Documentação: https://www.rdap.org/

    Retorna um dicionário com:
      success  → True se a consulta funcionou
      data     → dicionário com os campos do domínio
      error    → mensagem de erro (se houver)
    """
    url = f"https://rdap.org/domain/{domain}"

    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        # Extrai o status (pode ser uma lista)
        status = data.get("status", [])
        if isinstance(status, list):
            status_str = ", ".join(status) if status else "—"
        else:
            status_str = str(status)

        # Extrai datas de eventos (criação, expiração, atualização)
        events = {}
        for event in data.get("events", []):
            action = event.get("eventAction", "")
            date   = event.get("eventDate", "")[:10]  # só YYYY-MM-DD
            if action and date:
                events[action] = date

        # Extrai nameservers
        nameservers = [
            ns.get("ldhName", "").lower()
            for ns in data.get("nameservers", [])
            if ns.get("ldhName")
        ]

        return {
            "success": True,
            "error": "",
            "data": {
                "domain":      data.get("ldhName", domain).lower(),
                "handle":      data.get("handle", "—"),
                "status":      status_str,
                "registered":  events.get("registration", "—"),
                "updated":     events.get("last changed", events.get("expiration", "—")),
                "expiration":  events.get("expiration", "—"),
                "nameservers": ", ".join(nameservers[:4]) if nameservers else "—",
                "rdap_url":    url,
            }
        }

    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": "Sem conexão com a internet. Verifique sua rede.",
            "data": {}
        }
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "A API demorou demais para responder. Tente novamente.",
            "data": {}
        }
    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code if e.response else "?"
        if status_code == 404:
            return {
                "success": False,
                "error": f"Domínio '{domain}' não encontrado no RDAP. Verifique o nome.",
                "data": {}
            }
        return {
            "success": False,
            "error": f"Erro HTTP {status_code} ao consultar o domínio.",
            "data": {}
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Erro inesperado: {e}",
            "data": {}
        }
