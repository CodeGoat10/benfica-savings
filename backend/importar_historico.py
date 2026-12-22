import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
load_dotenv(Path(__file__).resolve().parent / ".env")

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

RAW_TEXT = """
Season 2021/2022 Liga Bwin Moreirense x Benfica = 1 x 2 = 6 Benfica x Arouca = 2 x 0 = 6 Gil Vicente x Benfica = 0 x 2 = 6 Benfica x Tondela = 2 x 1 = 6 Santa Clara x Benfica = 0 x 5 = 15 Benfica x Boavista = 3 x 1 = 9 Vitoria SC x Benfica = 1 x 3 = 9 Benfica x Portimonense = 0 x 1 = 0 Vizela x Benfica = 0 x 1 = 3 Estoril x Benfica = 1 x1 = 3 Benfica x Braga = 6 x 1 = 18 Belenenses x Benfica = 0 x 7 = 21 Benfica x Sporting = 1 x 3 = 3 Famalicão x Benfica = 1 x 4 = 12 Benfica x Maritimo = 7 x 1 = 21 Porto x Benfica = 3 x 1 = 3 Benfica x Paços Ferreira = 2 x 0 = 6 Benfica x Moreirense = 1 x 1 = 3 Arouca x Benfica = 0 x 2 = 6 Benfica x Gil Vicente = 1 x 2 = 3 Tondela x Benfica = 1 x 3 = 9 Benfica x Santa Clara = 2 x 1 = 6 Boavista x Benfica = 2 x 2 = 6 Benfica x Vitoria SC = 3 x 0 = 9 Portimonense x Benfica = 1 x 2 = 6 Benfica x Vizela = 1 x 1 = 3Benfica x Estoril = 2 x 1 = 6 Braga x Benfica = 3 x 2 = 6 Benfica x Belenenses = 3 x 1 = 9 Sporting x Benfica = 0 x 2 = 6 Benfica x Famalicão = 0 x 0 = 0 Maritimo x Benfica = 0 x 1 =3 Benfica x Porto = 0 x 1 =0 Paços Ferreira x Benfica =0 x 2 = 6 Champions League Spartak Moscovo x Benfica = 0 x 2 = 6 Benfica x Spartak Moscovo = 2 x 0 = 6 Benfica x PSV = 2 x 1 = 6 PSV x Benfica = 0 x 0 = 0 Dynamo Kiev x Benfica = 0 x 0 = 0 Benfica x Barcelona = 3 x 0 = 9 Benfica x Bayern Munich = 0 x 4 = 0 Bayern Munich x Benfica = 5 x 2 = 6 Barcelona x Benfica = 0 x 0 = 0 Benfica x Dynamo Kiev = 2 x 0 = 6 Benfica x Ajax = 2 x 2 = 6 Ajax x Benfica = 0 x 1 = 3 Benfica x Liverpool = 1 x 3 = 3 Liverpool x Benfica = 3 x 3 = 9 Taça de Portugal Trofense x Benfica = 1 x 2 = 6 Benfica x Paços Ferreira = 4 x 1 = 12 Porto x Benfica = 3 x 0 = 0Taça da Liga Vitoria SC x Benfica = 3 x 3 = 9 Benfica x SC Covilhã = 3 x 0 = 9 Benfica x Boavista = 1 x 1 = 3 Benfica x Sporting = 1 x 2 = 3 Amigaveis Benfica x SC Covilhã = 2 x 0 = 6 Benfica x Belenenses = 0 x 0 = 0 Benfica x Casa-Pia = 2 x 1 = 6 Benfica x Farense = 3 x 2 = 9 Benfica x Almeria = 2 x 1 = 6 Benfica x Lille = 1 x 0 = 3 Benfica x Marselha = 1 x 1 = 3
Season 2022/2023 Liga Bwin Benfica x Arouca = 4 x 0 = 24 Casa Pia x Benfica = 0 x 1 = 6 Boavista x Benfica = 0 x 3 = 18 Benfica x Paços Ferreira = 3 x 2 = 18 Benfica x Vizela = 2 x 1 = 12 Familicão x Benfica = 0 x 1 = 6 Benfica x Maritimo = 5 x 0 = 30 V. guimarães x Benfica = 0 x 0 = 0 Benfica x Rio Ave = 4 x 2 = 24 Porto x Benfica = 0 x 1 = 6Benfica x Chaves = 5 x 0 = 30 Estoril x Benfica = 1 x 5 = 30 Benfica x Gil Vicente = 3 x 1 = 18 Braga x Benfica = 3 x 0 = 0 Benfica x Portimonense = 1 x 0 = 6 Benfica x Sporting = 2 x 2 = 12 Santa Clara x Benfica = 0 x 3 = 18 Arouca x Benfica = 0 x 3 = 18 Benfica x Casa Pia = 3 x 0 = 18 Paços Ferreira x Benfica = 0 x 2= 12 Benfica x Boavista = 3 x 1 = 18 Vizela x Benfica = 0 x 2 = 12 Benfica x Famalicão = 3 x 0 = 18 Maritimo x Benfica = 0 x 3 = 18 Benfica x V.Guimarães = 3 x 0 = 18 Rio Ave x Benfica = 0 x 1 = 6 Benfica x Porto = 1 x 2 = 6 Chaves x Benfica = 1 x 0 = 0 Benfica x Estoril = 1 x 0 = 6 Gil Vicente x Benfica = 0 x 2 = 12 Benfica x Braga = 1 x 0 = 6 Portimonense x Benfica = 1 x 5 = 30 Sporting x Benfica = 2 x 2 = 12 Benfica x Santa Clara = 3 x 0 = 18 Amigaveis Benfica x Reading = 2 x 0 = 12 Benfica x Nice = 3 x 0 = 18 Benfica x Fulham = 5 x 1 = 30Benfica x Girona = 4 x 2 = 24 Benfica x NewCastle = 3 x 2 = 18 Benfica x Sevilla = 0 x 1 = 0 Champions League Benfica x Midjyland = 4 x 1 = 24 Midjyland x Benfica = 1 x 3 = 18 Dinamo x Benfica = 0 x 2 = 12 Benfica x Dinamo = 3 x 0 = 18 Benfica x Maccabi Haifa = 2 x 0 = 12 Juventus x Benfica = 1 x 2 = 12 Benfica x PSG = 1 x 1 = 6 PSG x Benfica = 1 x 1 = 6 Benfica x Juventus = 4 x 3 = 24 Maccabi Haifa x Benfica = 1 x 6 = 36 Brugge x Benfica = 0 x 2 = 12 Benfica x Brugge = 5 x 1 = 30 Benfica x Inter = 0 x 2 = 0 Inter x Benfica = 3 x 3 = 18 Taça Portugal Caldas x Benfica = 1 x 1 = 6 Estoril x Benfica = 0 x 1 = 6 Varzim x Benfica = 0 x 2 = 12 Braga x Benfica = 1 x 1= 6 Taça Liga Estrela Amadora x Benfica = 2 x 3 = 18Benfica x Penafiel = 2 x 0 = 12 Moreirense x Benfica = 1 x 1 = 6
Season 2023/2024 Liga Boavista x Benfica = 3 x 2 = 12€ Benfica x Estrela da Amadora = 2 x 0 = 6€ Gil Vicente x Benfica = 2 x 3 = 18€ Benfica x V.Guimarães = 4 x 0 = 24€ Vizela x Benfica = 1 x 2 = 12€ Portimonense x Benfica = 1 x 3 = 18€ Benfica x Porto = 1 x 0 = 6 € Estoril x Benfica = 0 x 1 = 6€ Benfica x Casa Pia = 1 x 1 = 6€ Chaves x Benfica = 0 x 2 = 12€ Benfica x Sporting = 2 x 1 = 12€ Moreirense x Benfica = 0 x 0 = 0€ Benfica x Farense = 1 x 1 = 6€ Braga x Benfica = 0 x 1 = 6€ Benfica x Famalicão = 3 x 0 = 18€ Arouca x Benfica = 0 x 3 = 18€ Benfica x Rio Ave = 4 x 1 = 24€ Benfica x Boavista = 2 x 0 = 12€ Amadora x Benfica = 1 x 4 = 24€ Benfica x Gil Vicente = 3 x 0 = 18€ V. Guimarães x Benfica = 2 x 2 = 12€ Benfica x Vizela = 6 x 1 = 36€ Benfica x Portimonense = 4 x 0 = 24€ Porto x Benfica = 5 x 0 = 0€Benfica x Estoril = 3 x 1 = 18€ Casa Pia x Benfica = 0 x 1 = 6€ Benfica x Chaves = 1 x 0 = 6€ Sporting x Benfica = 2 x 1 = 6€ Supertaça Benfica x Porto = 2 x 0 = 12€ Champions League Benfica x RB Salzburg = 0 x 2 = 0€ Inter x Benfica = 1 x 0 = 0€ Benfica x Real Sociedad = 0 x 1 = 0€ Real Sociedad x Benfica = 3 x 1 = 6€ Benfica x Inter = 3 x 3 = 18€ RB Salzburg x Benfica = 1 x 3 = 18€ Liga Europa Benfica x Toulouse = 2 x 1 = 12€ Toulouse x Benfica = 0 x 0 = 0€ Benfica x Rangers = 2 x 2 = 12€ Rangers x Benfica = 0 x 1 = 6€ Benfica x Marselha = 2 x 1 = 12€Taça de Portugal Lusitania x Benfica = 1 x 4 = 24€ Benfica x Famalicão = 2 x 0 = 12€ Benfica x Braga = 3 x 2 = 18€ Vizela x Benfica = 1 x 2 = 12€ Sporting x Benfica = 2 x 1 = 6€ Benfica x Sporting = 2 x 2 = 12€ Taça da Liga Arouca X Benfica = 0 x 2 = 12€ Benfica x AVS = 4 x 1 = 24€ Benfica x Estoril = 1 x 1 = 6€ Amigáveis Benfica x Southampton = 2 x 0 = 12€ Basileia x Benfica = 1 x 3 = 18€ Al-Nassr x Benfica = 1 x 4 = 24€ Benfica x Celta de Vigo = 2 x 0 = 12€ Benfica x Burnley = 0 x 2 = 0€
Season 2024/2025 Liga Familicão x Benfica = 2 x 0 = 0€ Benfica x Casa Pia = 3 x 0 = 18€ Benfica x Estrela = 1 x 0 = 3€ Moreirense x Benfica = 1 x 1 = 3€ Benfica x Santa Clara = 4 x 1 = 24€ Boavista x Benfica = 0 x 3 = 18€ Benfica x Gil Vicente = 5 x 1 = 30€Nacional x Benfica = 0 x 2 = 12€ Benfica x Rio Ave = 5 x 0 = 30€ Farense x Benfica = 1 x 2 = 12€ Benfica x Porto = 4 x 1 = 24€ Arouca x Benfica = 0 x 2 = 12€ Benfica x V. Guimarães = 1 x 0 = 6€ AVS x Benfica = 1 x 1 = 6€ Benfica x Estoril = 3 x 0 = 18€ Sporting x Benfica = 1 x 0 = 0€ Benfica x Braga = 1 x 2 = 6€ Benfica x Famalicão = 4 x 0 = 24€ Casa Pia x Benfica = 3 x 1 = 6€ Estrela x Benfica =2 x 3 = 18€ Benfica x Moreirense = 3 x 2 = 18€ Santa Clara x Benfica = 0 x 1 = 6€ Benfica x Boavista = 3 x 0 = 18€ Gil Vicente x Benfica = 0 x 3 = 18€ Benfica x Nacional = 3 x 0 = 18€ Rio Ave x Benfica = 2 x 3 = 18€ Benfica x Farense = 2 x 1 = 12€ Porto x Benfica = 1 x 4 = 24€ Benfica x Arouca = 2 x 2 = 12€ V. Guimarães x Benfica = 0 x 3 = 18€ Benfica x AVS = 6 x 0 = 30€ Estoril x Benfica = 1 x 2= 12€ Benfica x Sporting = 1 x 1 = 6€ Braga x Benfica = 1 x 1 = 6€ Champions League Estrela Vermelha × Benfica = 0 × 2 = 12€ Benfica x Atlético Madrid = 4 x 0= 24€ Bayern x Benfica = 1 x 0= 0€ Monaco x Benfica = 2 x 3 = 18€ Benfica x Bolonha = 0 x 0 = 0€ Benfica x Barcelona = 4 x 5 = 24€ Juventus x Benfica = 0 x 2 = 12€ Monaco x Benfica = 0 x 1 = 6€ Benfica x Monaco = 3 x 3 = 18€ Benfica x Barcelona = 0 x 1 = 0€ Barcelona x Benfica = 3 x 1 = 6€ Taça de Portugal Pevidém x Benfica = 0 x 2 = 12€ Benfica x Estrela da Amadora = 7 x 0 = 42€ Farense x Benfica = 1 x 3 = 18€ Benfica x Braga = 1 x 0 = 6€ Tirsense x Benfica = 0 x 5 = 30€ Benfica x Tirsense = 4 x 0 = 24€ Benfica x Sporting = 1x 3 = 6€ Taça da Liga Benfica x Santa Clara = 3 x 0 = 18€ Benfica x Braga = 3 x 0 = 18€ Benfica x Sporting = 1 x 1 = 6€ Eusébio Cup Benfica x Feyenoord = 5 x 0 = 30€Amigáveis Benfica x Farense = 5 x 0 = 30€ Benfica x Celta de Vigo = 2 x 2 = 12€ Benfica x Almeria = 3 x 1 = 18€ Benfica x Brentford = 1 x 1 = 6€ Benfica x Fulham = 0 x 1= 0€ Mundial de clubes Benfica x Boca juniores = 2 x 2 = 12€ Benfica x Auckland = 6 x 0 = 36€ Benfica x Bayern = 1 x 0 = 6€ Benfica x Chelsea = 1 x 4 = 6€
Season 2025/2026 Liga Benfica x Rio Ave = 1 x 1 = 6€ Estrela da Amadora x Benfica = 0 x 1 = 6€ Benfica x Tondela = 3 x 0 = 18€ Alverca x Benfica = 1 x 2 = 12€ Benfica x Santa Clara = 1 x 1 = 6€ AVS x Benfica = 0 x 3 = 18€ Benfica x Gil Vicente = 2 x 1 = 12€ Porto x Benfica = 0 x 0 = 0€ Benfica x Arouca = 5 x 0 = 30€ Vitória x Benfica = 0 x 3 = 18€ Benfica x Casa Pia = 2 x 2 = 12€ Nacional x Benfica = 1 x 2 = 12€ Benfica x Sporting = 1 x 1 = 6€ Moreirense x Benfica = 0 x 4 = 24€Benfica x Famalicão = 1 x 0 = 6€ Braga x Benfica = 2 x 2 = 12€ Benfica x Estoril = 2 x 1= 12€ Rio Ave x Benfica = 0 x 2 = 12€ Benfica x Estrela da Amadora = 3 x 0 = 18€ Tondela x Benfica = 0 x 0 = 0€ Benfica x Alverca = 2 x 1 = 12€ Santa Clara x Benfica = 1 x 2 = 12€ Benfica x AVS = 3 x 0 = 18€ Gil Vicente x Benfica = 1 x 2 = 12€ Benfica x Porto = 2 x 2 = 12€ Arouca x Benfica = 1 x 2 = 12€ Benfica x Vitoria = 3 x 0 = 18€ Casa Pia x Benfica = 1 x 1 = 6€ Benfica x Nacional = 2 x 0 = 12€ Sporting x Benfica = 1 x 2 = 12€ Benfica x Moreirense = 4 x 1 = 24€ Famalicão x Benfica = 2 x 2 = 12€ Benfica x Braga = 2 x 2 = 12€ Estoril x Benfica = 1 x 3 =18€ Eusébio Cup Benfica x Fenerbahçe = 3 x 2 = 18€ Supertaça Sporting x Benfica = 0 x 1 = 6€ Champions League Nice x Benfica = 0 x 2 = 12€Benfica x Nice = 2 x 0 = 12€ Fenerbahçe x Benfica = 0 x 0 = 0€ Benfica x Fenerbahçe = 1 x 0 = 6€ Benfica x Qarabag = 2 x 3 = 12€ Chelsea x Benfica = 1 x 0 = 0€ Newcastle x Benfica = 3 x 0 = 0€ Benfica x Leverkusen = 0 x 1 = 0€ Ajax x Benfica = 0 x 2 = 12€ Benfica x Napoli = 2 x 0 = 12€ Juventus x Benfica = 2 x 0 = 0€ Benfica x Real Madrid = 4 x 2 = 24€ Benfica x Real Madrid = 0 x 1 = 0€ Taça de Portugal Chaves x Benfica = 0 x 2 = 12€ Atelico SC x Benfica = 0 x 2 = 12€ Farense x Benfica = 0 x 2 = 12€ Porto x Benfica = 1 x 0 = 0€ Taça da Liga Benfica x Tondela = 3 x 0 = 18€ Benfica x Braga = 1 x 3= 6€
"""

COMP_MAP = [
    ("Champions League", "Competições Europeias"),
    ("Liga Europa", "Competições Europeias"),
    ("Taça de Portugal", "Taça de Portugal"),
    ("Taça Portugal", "Taça de Portugal"),
    ("Taça da Liga", "Taça da Liga"),
    ("Taça Liga", "Taça da Liga"),
    ("Supertaça", "Supertaça"),
    ("Mundial de clubes", "Mundial de Clubes"),
    ("Eusébio Cup", "Amigáveis"),
    ("Amigáveis", "Amigáveis"),
    ("Amigaveis", "Amigáveis"),
    ("Liga Bwin", "Liga Portugal"),
    ("Liga", "Liga Portugal"),
]

def importar():
    # Normalizar separadores e colagens (ex: "30€Benfica" -> "30€ Benfica")
    texto = RAW_TEXT.replace("×", "x")
    texto = re.sub(r"(\d\s*€?)(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])", r"\1 ", texto)

    blocos_epoca = re.split(r"Season\s+(\d{4}/\d{4})", texto)
    registos = []
    proximo_id = 9000001

    for i in range(1, len(blocos_epoca), 2):
        epoca_longa = blocos_epoca[i]
        ano_ini = int(epoca_longa[:4])
        epoca_curta = f"{ano_ini}/{str(ano_ini + 1)[-2:]}"
        conteudo = blocos_epoca[i + 1]

        # Marcar início de cada competição
        for raw_c, norm_c in COMP_MAP:
            conteudo = re.sub(rf"\b{re.escape(raw_c)}\b", f"||COMP:{norm_c}||", conteudo)

        partes_comp = conteudo.split("||COMP:")
        data_base = datetime(ano_ini, 8, 1, 18, 0, 0)
        contador_epoca = 0

        for parte in partes_comp:
            if "||" not in parte:
                continue
            competicao, corpo = parte.split("||", 1)

            # Extrair jogos: "Equipa A x Equipa B = G1 x G2 = Valor"
            padrao = re.compile(
                r"([A-Za-zÀ-ÿ0-9.\-\s]+?)\s+[xX]\s+([A-Za-zÀ-ÿ0-9.\-\s]+?)\s*=\s*(\d+)\s*[xX]\s*(\d+)\s*=\s*\d+\s*€?"
            )
            for m in padrao.finditer(corpo):
                casa = m.group(1).strip()
                fora = m.group(2).strip()
                g_casa = int(m.group(3))
                g_fora = int(m.group(4))

                em_casa = "benfica" in casa.lower()
                adversario = fora if em_casa else casa
                data_jogo = (data_base + timedelta(days=contador_epoca * 4)).isoformat()

                registos.append({
                    "id": proximo_id,
                    "epoca": epoca_curta,
                    "data_jogo": data_jogo,
                    "competicao": competicao,
                    "adversario": adversario,
                    "em_casa": em_casa,
                    "golos_benfica": g_casa if em_casa else g_fora,
                    "golos_adversario": g_fora if em_casa else g_casa,
                    "teve_penaltis": False,
                    "estado": "TERMINADO",
                    "pago": True,
                })
                proximo_id += 1
                contador_epoca += 1

        print(f"Época {epoca_curta}: {contador_epoca} jogos preparados.")

    if registos:
        # Inserir em lotes de 100
        for idx in range(0, len(registos), 100):
            supabase.table("jogos").upsert(registos[idx:idx + 100], on_conflict="id").execute()
        print(f"\nTotal de {len(registos)} jogos históricos importados como PAGOS!")

if __name__ == "__main__":
    importar()