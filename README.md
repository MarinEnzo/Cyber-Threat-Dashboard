# 🛡️ Cyber Threat Dashboard
### IP & Domain Intelligence Tool

Ferramenta desktop de Threat Intelligence para consulta de IPs e domínios, com interface gráfica estilo SOC, histórico local e exportação de relatórios.

> ⚠️ **Uso ético:** Esta ferramenta consulta apenas dados públicos disponíveis via APIs abertas.
> Não realiza varredura, ataque ou qualquer atividade ofensiva.
> Desenvolvida exclusivamente para fins educacionais.

---

## 🖥️ Interface

```
┌─────────────────────────────────────────────────────────────┐
│  ◉  CYBER THREAT DASHBOARD  //  IP & Domain Intelligence    │
├─────────────────────────────────────────────────────────────┤
│  TARGET ›  [ 8.8.8.8_________________ ]  ▶ ANALISAR  [ IP ] │
├───────────────────────────────┬─────────────────────────────┤
│  ◈ RESULTADO DA ANÁLISE       │  ◈ HISTÓRICO                │
│                               │                             │
│  ┌─────────────┐ ┌─────────┐  │  IP/DOM   TIPO  HORA  RESULT│
│  │ 8.8.8.8     │ │ EUA [US]│  │  8.8.8.8  IP    10:22 ...  │
│  └─────────────┘ └─────────┘  │  g.com    DOM   10:18 ...  │
│  ┌─────────────┐ ┌─────────┐  │                             │
│  │ Mountain V. │ │California│ │  [ ⬇ EXPORTAR CSV ] [🗑 LIM]│
│  └─────────────┘ └─────────┘  │                             │
│  ┌──────────────────────────┐  │                             │
│  │ Google LLC               │  │                             │
│  └──────────────────────────┘  │                             │
├───────────────────────────────┴─────────────────────────────┤
│  ✔ Consulta de IP concluída: 8.8.8.8    ⚠ uso ético        │
└─────────────────────────────────────────────────────────────┘
```

---

## ✨ Funcionalidades

- **Consulta de IP** — país, cidade, região, ISP, organização, ASN e coordenadas geográficas
- **Consulta de domínio** — status RDAP, datas de registro/expiração e nameservers
- **Detecção automática** do tipo de entrada (IP ou domínio) com badge em tempo real
- **Histórico local** em SQLite — persiste entre sessões, sem necessidade de login
- **Exportação em CSV** com timestamp no nome do arquivo
- **Tema escuro** estilo terminal SOC com paleta em ciano/verde
- **Thread-safe** — consultas à API não travam a interface gráfica
- **Tratamento de erros** — mensagens amigáveis se a API falhar ou a rede cair

---

## 📁 Estrutura do projeto

```
CyberThreatDashboard/
├── src/
│   ├── main.py          # Interface gráfica e lógica principal (Tkinter)
│   ├── api_client.py    # Chamadas HTTP para ip-api.com e rdap.org
│   ├── database.py      # Criação e gerenciamento do SQLite
│   ├── utils.py         # Validação de IP/domínio e utilitários
│   └── exporter.py      # Exportação do histórico para CSV
├── data/
│   └── history.db       # Banco SQLite (criado automaticamente)
├── exports/
│   └── history_*.csv    # Relatórios exportados
├── screenshots/
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Como executar

**Requisitos:** Python 3.8 ou superior

### 1. Clone o repositório
```bash
git clone https://github.com/SEU_USUARIO/CyberThreatDashboard.git
cd CyberThreatDashboard
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

> A única dependência externa é `requests`. Tkinter e SQLite já vêm com o Python.
>
> **Linux:** se não tiver Tkinter, instale com:
> ```bash
> sudo apt install python3-tk
> ```

### 3. Execute
```bash
python src/main.py
```

---

## 📊 Exemplo de saída

### Consulta de IP (`8.8.8.8`)
| Campo | Valor |
|---|---|
| IP | 8.8.8.8 |
| País | United States [US] |
| Cidade | Mountain View |
| Região | California |
| ISP | Google LLC |
| Organização | Google LLC |
| ASN | AS15169 Google LLC |
| Coordenadas | 37.4056° N, 122.0775° W |

### Consulta de domínio (`github.com`)
| Campo | Valor |
|---|---|
| Domínio | github.com |
| Status | client delete prohibited, client transfer prohibited |
| Registrado em | 2007-01-26 |
| Expira em | 2025-01-26 |
| Nameservers | ns1.p16.dynect.net, ns2.p16.dynect.net |

### Histórico exportado (`exports/history_20260608_101500.csv`)
```csv
id,value,type,timestamp,result,success
3,github.com,domain,2026-06-08 10:15:00,Status: active | NS: ns1.p16.dynect.net,Sim
2,1.1.1.1,ip,2026-06-08 10:12:33,Sydney, AU | Cloudflare,Sim
1,8.8.8.8,ip,2026-06-08 10:10:01,Mountain View, US | Google LLC,Sim
```

---

## 🔌 APIs utilizadas

| API | Uso | Limite gratuito |
|---|---|---|
| [ip-api.com](http://ip-api.com) | Geolocalização de IPs | 45 req/min (sem chave) |
| [rdap.org](https://rdap.org) | Dados de registro de domínios | Sem limite declarado |

Nenhuma chave de API é necessária. O projeto funciona out-of-the-box.

---

## 🧱 Decisões técnicas

**Por que Tkinter e não CustomTkinter/PyQt?**
Tkinter vem com o Python por padrão — zero dependências extras para a GUI. O tema escuro foi implementado manualmente com cores explícitas, o que demonstra entendimento da ferramenta em vez de depender de temas prontos.

**Por que SQLite?**
Simples, sem servidor, sem configuração. Ideal para histórico local em ferramentas desktop. O mesmo padrão usado por browsers e apps mobile para armazenamento local.

**Por que threads separadas para as chamadas de API?**
Tkinter é single-thread. Rodar I/O de rede na thread principal congela a interface. A solução usa `threading.Thread` + `root.after()` para comunicação thread-safe com a GUI — padrão produtor/consumidor.

---

## 💼 O que este projeto demonstra para uma vaga júnior de cibersegurança

| Competência | Como aparece no projeto |
|---|---|
| **Threat Intelligence** | Consulta estruturada de IPs/domínios, conceitos de RDAP e geolocalização |
| **Análise de dados** | Parsing de respostas JSON de APIs, exibição estruturada em cards |
| **Ferramentas SOC** | Interface estilo dashboard com histórico e exportação — fluxo real de analista |
| **Python organizado** | 5 módulos com responsabilidades separadas, comentários didáticos |
| **Tratamento de erros** | Timeouts, falhas de rede e entradas inválidas tratadas com mensagens claras |
| **Banco de dados** | SQLite para persistência de histórico entre sessões |
| **GUI desktop** | Interface funcional e temática construída com Tkinter puro |
| **Ética em segurança** | Apenas dados públicos, sem varredura ou atividade ofensiva |

---

## 📚 Referências

- [ip-api.com Documentation](http://ip-api.com/docs)
- [RDAP — IANA](https://www.iana.org/help/rdap)
- [MITRE ATT&CK — Threat Intelligence](https://attack.mitre.org/)
- [Python socket module](https://docs.python.org/3/library/socket.html)
- [Python sqlite3 module](https://docs.python.org/3/library/sqlite3.html)

---

## ⚖️ Aviso Legal

Este projeto foi desenvolvido exclusivamente para fins educacionais.
Consulta apenas dados públicos via APIs abertas.
Não realiza nenhuma atividade ofensiva, varredura ou exploração.
O uso indevido é de responsabilidade exclusiva do usuário.
