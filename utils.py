# ============================================================
#  src/utils.py
#  Responsabilidade: funções auxiliares de validação.
#  Determina se a entrada do usuário é um IP ou um domínio.
# ============================================================

import re
import socket


def resolve_domain_to_ip(domain: str) -> dict:
    """
    Resolve um domínio para seu endereço IPv4 via DNS.

    Usa socket.getaddrinfo() para garantir que apenas IPv4 seja retornado
    (AF_INET), evitando endereços IPv6 que a ip-api.com não aceita bem.

    Retorna:
      {"success": True,  "ip": "142.250.79.46"}   → resolução OK
      {"success": False, "error": "mensagem"}      → domínio inválido / sem DNS
    """
    try:
        # getaddrinfo retorna lista de tuplas; pegamos o primeiro IPv4
        results = socket.getaddrinfo(domain, None, socket.AF_INET)
        ip = results[0][4][0]  # estrutura: (family, type, proto, canonname, (ip, port))
        return {"success": True, "ip": ip}
    except socket.gaierror:
        # Nome não resolvido (NXDOMAIN, sem conexão, etc.)
        return {
            "success": False,
            "error": f"Não foi possível resolver '{domain}'.\nVerifique o nome do domínio e sua conexão."
        }
    except Exception as e:
        return {"success": False, "error": f"Erro inesperado ao resolver DNS: {e}"}


def classify_input(value: str) -> str:
    """
    Classifica a entrada do usuário como 'ip', 'domain' ou 'invalid'.

    Estratégia:
      1. Tenta interpretar como endereço IP (IPv4)
      2. Se não for IP, verifica se parece um domínio válido
      3. Caso contrário, retorna 'invalid'
    """
    value = value.strip()

    if not value:
        return "invalid"

    # ── Verificação de IP ────────────────────────────────────
    # socket.inet_aton() aceita apenas IPv4 válidos.
    # Exemplos válidos: 192.168.0.1, 8.8.8.8, 1.1.1.1
    try:
        socket.inet_aton(value)
        # Confirma que tem exatamente 4 octetos (inet_aton aceita "192.168" tbm)
        parts = value.split(".")
        if len(parts) == 4 and all(p.isdigit() for p in parts):
            return "ip"
    except socket.error:
        pass

    # ── Verificação de domínio ───────────────────────────────
    # Regex simples: aceita domínios como google.com, sub.dominio.com.br
    domain_pattern = re.compile(
        r"^(?:[a-zA-Z0-9]"         # começa com letra ou número
        r"(?:[a-zA-Z0-9\-]{0,61}"  # pode ter hífen no meio
        r"[a-zA-Z0-9])?\.)+"       # cada label separado por ponto
        r"[a-zA-Z]{2,}$"           # TLD com pelo menos 2 letras
    )
    if domain_pattern.match(value):
        return "domain"

    return "invalid"


def format_coordinates(lat: float, lon: float) -> str:
    """Formata latitude e longitude para exibição amigável."""
    lat_dir = "N" if lat >= 0 else "S"
    lon_dir = "E" if lon >= 0 else "W"
    return f"{abs(lat):.4f}° {lat_dir}, {abs(lon):.4f}° {lon_dir}"


def truncate(text: str, max_len: int = 60) -> str:
    """Trunca texto longo para caber em células da tabela."""
    if not text:
        return "—"
    return text if len(text) <= max_len else text[:max_len - 3] + "..."
