import os
import re
from datetime import datetime
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
load_dotenv(Path(__file__).resolve().parent / ".env")

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]

PAGE_URL = "https://www.slbenfica.pt/pt-pt/futebol/calendario"
API_URL = "https://www.slbenfica.pt/api/sitecore/Calendar/CalendarEvents"

# Torneios do payload oficial (inclui Liga, Taça, Taça da Liga, Europa e Amigáveis)
TOURNAMENTS = [
    "sr:tournament:853",
    "sr:tournament:679",
    "sr:tournament:238",
    "sr:tournament:327",
    "sr:tournament:336",
]

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def mapear_competicao(nome_liga: str) -> str:
    nome = (nome_liga or "").lower()
    if "liga portugal" in nome or "primeira liga" in nome:
        return "Liga Portugal"
    if "taça de portugal" in nome or "taca de portugal" in nome:
        return "Taça de Portugal"
    if "taça da liga" in nome or "taca da liga" in nome or "allianz" in nome:
        return "Taça da Liga"
    if "champions" in nome or "europa" in nome or "conference" in nome:
        return "Competições Europeias"
    if "amig" in nome or "particular" in nome or "pré-época" in nome or "eusebio" in nome:
        return "Amigáveis"
    return nome_liga.strip() or "Outras Competições"


def parse_data(texto_data: str) -> str:
    try:
        dt = datetime.strptime(texto_data.strip(), "%m/%d/%Y %I:%M:%S %p")
        return dt.isoformat()
    except ValueError:
        return datetime.now().isoformat()


def extrair_id_numerico(match_id: str) -> int:
    digitos = re.findall(r"\d+", match_id or "")
    return int(digitos[-1]) if digitos else abs(hash(match_id)) % (10**12)

def epoca_atual() -> str:
    hoje = datetime.now()
    ano_inicio = hoje.year if hoje.month >= 7 else hoje.year - 1
    return f"{ano_inicio}/{str(ano_inicio + 1)[-2:]}"

SEASON_LABEL = epoca_atual()

def obter_todos_os_jogos() -> list:
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "Accept-Language": "pt-PT,pt;q=0.9",
    })

    # 1. Abrir a página principal para obter cookies e o __RequestVerificationToken
    r_page = session.get(PAGE_URL, timeout=20)
    r_page.raise_for_status()
    soup_page = BeautifulSoup(r_page.text, "html.parser")
    token_input = soup_page.find("input", {"name": "__RequestVerificationToken"})
    token = token_input["value"] if token_input else ""

    post_headers = {
        "Content-Type": "application/json",
        "Origin": "https://www.slbenfica.pt",
        "Referer": PAGE_URL,
        "X-Requested-With": "XMLHttpRequest",
        "__RequestVerificationToken": token,
    }

    itens_por_id = {}

    # 2. Pedir jogos passados ("last") e próximos jogos ("next"), paginados
    for menu in ("last", "next"):
        for page in range(0, 15):  # limite de segurança de 15 páginas
            payload = {
                "filters": {
                    "Menu": menu,
                    "Modality": "{ECCFEB41-A0FD-4830-A3BB-7E57A0A15D00}",
                    "IsMaleTeam": True,
                    "Rank": "16094ecf-9e78-4e3e-bcdf-28e4f765de9f",
                    "Tournaments": TOURNAMENTS,
                    "Seasons": [SEASON_LABEL],
                    "PageNumber": page,
                }
            }
            resp = session.post(API_URL, json=payload, headers=post_headers, timeout=20)
            resp.raise_for_status()

            soup = BeautifulSoup(resp.text, "html.parser")
            itens = soup.select("div.calendar-item")
            if not itens:
                break

            novos = 0
            for item in itens:
                mid = item.get("matchid") or item.get("matchId")
                if mid and mid not in itens_por_id:
                    itens_por_id[mid] = item
                    novos += 1

            # Se a página só repetiu jogos já vistos, para a paginação
            if novos == 0:
                break

    print(f"Total de jogos únicos obtidos do site do Benfica: {len(itens_por_id)}")
    return list(itens_por_id.values())

def sincronizar():
    itens = obter_todos_os_jogos()
    registos = []

    for item in itens:
        match_id = item.get("matchid") or item.get("matchId")
        if not match_id:
            continue

        classes = item.get("class", [])
        if "finished" in classes:
            estado = "TERMINADO"
        elif "live" in classes:
            estado = "EM_CURSO"
        else:
            estado = "AGENDADO"

        comp_el = item.select_one(".calendar-competition")
        competicao = mapear_competicao(comp_el.get_text(strip=True) if comp_el else "")

        data_el = item.select_one(".startDateForCalendar")
        data_jogo = parse_data(data_el.get_text(strip=True)) if data_el else datetime.now().isoformat()

        casa_el = item.select_one(".home-team .calendar-item-team-name")
        fora_el = item.select_one(".away-team .calendar-item-team-name")
        if not casa_el or not fora_el:
            continue

        nome_casa = casa_el.get_text(strip=True)
        nome_fora = fora_el.get_text(strip=True)

        em_casa = "benfica" in nome_casa.lower()
        adversario = nome_fora if em_casa else nome_casa

        scores = item.select(".calendar-generic-result .team-score")
        g_casa = 0
        g_fora = 0
        if len(scores) >= 2:
            try:
                g_casa = int(re.findall(r"\d+", scores[0].get_text(strip=True))[0])
                g_fora = int(re.findall(r"\d+", scores[1].get_text(strip=True))[0])
            except (IndexError, ValueError):
                pass

        desc_el = item.select_one(".calendar-screen-reader-only")
        desc_texto = desc_el.get_text(" ", strip=True).lower() if desc_el else ""
        teve_penaltis = "penálti" in desc_texto or "penalti" in desc_texto or "g.p." in desc_texto

        registos.append({
            "id": extrair_id_numerico(match_id),
            "epoca": SEASON_LABEL,
            "data_jogo": data_jogo,
            "competicao": competicao,
            "adversario": adversario,
            "em_casa": em_casa,
            "golos_benfica": g_casa if em_casa else g_fora,
            "golos_adversario": g_fora if em_casa else g_casa,
            "teve_penaltis": teve_penaltis,
            "estado": estado,
        })

    if registos:
        supabase.table("jogos").upsert(registos, on_conflict="id").execute()
        print(f"Sincronizados {len(registos)} jogos com sucesso no Supabase!")


if __name__ == "__main__":
    sincronizar()