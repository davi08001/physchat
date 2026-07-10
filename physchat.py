import math
import sys
import json
import os
import discord
from discord.ext import commands

# =====================================================================
# MOTOR DA INTELIGÊNCIA ARTIFICIAL (SEU MOLDE ORIGINAL AJUSTADO)
# =====================================================================
class sistem:
    def __init__(self):
        self.vocabulario = set()
        self.catftotais = {}
        self.cat = set()
        self.catfrequencia = {}
        self.palavras_por_cat = {}
    
    def vetoriar(self, texto):
        return texto.lower().replace(",", "").replace("?", "").replace("!", "").replace(".", "").replace("...", "").replace("-", "").replace("1", "i").replace("3", "e").replace("4", "a").replace("0", "o").split()
       
    def censurar(self, texto_usuario):
        palavras_frase = texto_usuario.split()
        frase_censurada = []
        for palavra in palavras_frase:
            palavra_limpa = palavra.lower().replace(",", "").replace("?", "").replace("!", "").replace(".", "").replace("-", "")
            peso_palavrao = self.catfrequencia.get("palavrão", {}).get(palavra_limpa, 0)
            peso_ofensa = self.catfrequencia.get("ofensas", {}).get(palavra_limpa, 0)
            if peso_palavrao > 0 or peso_ofensa > 0:
                frase_censurada.append("#" * len(palavra))
            else:
                frase_censurada.append(palavra)
        return " ".join(frase_censurada)

    def treinar(self, dados):
        for texto, cat in dados:
            self.cat.add(cat)
            palavras = self.vetoriar(texto)
            if cat not in self.catftotais:
                self.catftotais[cat] = 0
                self.catfrequencia[cat] = {}
                self.palavras_por_cat[cat] = []
            self.catftotais[cat] += 1
            for palavra in palavras:
                self.vocabulario.add(palavra)
                
                    
                if len(palavra) > 2:
                    self.palavras_por_cat[cat].append(palavra)
                if palavra not in self.catfrequencia[cat]:
                    self.catfrequencia[cat][palavra] = 0
                self.catfrequencia[cat][palavra] += 1

    def possibilidade(self, texto_u):
        palavras = self.vetoriar(texto_u)
        melhorcat = None
        maiorprob = -float('inf')
        totalf = sum(self.catftotais.values())
        for categoria in self.cat:
            prob_cat = self.catftotais[categoria] / totalf
            log_probabilidade = math.log(prob_cat)
            total_palavras_na_cat = sum(self.catfrequencia[categoria].values())
            tamanho_vocabulario = len(self.vocabulario)
            for palavra in palavras:
                vezes_apareceu = self.catfrequencia[categoria].get(palavra, 0)
                prob_palavra = (vezes_apareceu + 1) / (total_palavras_na_cat + tamanho_vocabulario)
                log_probabilidade += math.log(prob_palavra)
            if log_probabilidade > maiorprob:
                maiorprob = log_probabilidade
                melhorcat = categoria
        return melhorcat

# =====================================================================
# CARREGAMENTO DO BANCO DE DADOS EXTERNO (ARQUIVO JSON)
# =====================================================================
bancodados = "memoria_ia.json"

if os.path.exists(bancodados):
    with open(bancodados, "r", encoding="utf-8") as f:
        dados_treino = json.load(f)
    print("-> Banco de dados externo do PhysChat carregado com sucesso!")
else:
    print(f"[ERRO]: Arquivo {bancodados} não encontrado na pasta! Certifique-se de criá-lo.")
    sys.exit()

# Inicializa e treina o motor da IA com os dados do arquivo
ia = sistem()
ia.treinar(dados_treino)

# =====================================================================
# INTERFACE DE EVENTOS DO DISCORD
# =====================================================================
# Ativa as permissões de leitura exigidas pelo painel do Discord (Intents)
intents = discord.Intents.default()
intents.message_content = True

# Cria o cliente do Bot. O prefixo '!' ativa a escuta de comandos básicos
bot = commands.Bot(command_prefix="!", intents=intents)

# Alarme 1: Executa quando o script faz o login nos servidores do Discord com sucesso
@bot.event
async def on_ready():
    print(f"\n=====================================")
    print(f"=== PhysChat ONLINE NO DISCORD ===")
    print(f"Logado com sucesso como: {bot.user.name}")
    print(f"=====================================\n")

# Alarme 2: Executa TODA VEZ que qualquer pessoa digita algo em qualquer chat que o bot está
@bot.event
async def on_message(message):
    # Regra de Segurança: Impede que o bot analise e responda às próprias mensagens (evita loops infinitos)
    if message.author == bot.user:
        return

    texto = message.content
    if not texto:
        return

    # Passa o texto pelas engrenagens do seu motor de IA
    texto_censurado = ia.censurar(texto)
    tema = ia.possibilidade(texto)

    # Se o texto censurado mudou (significa que alguma palavra virou '#')
    if texto_censurado != texto:
        try:
            # Apaga a mensagem original contendo a violação
            await message.delete()
            
            # Cria a resposta marcando o usuário infrator e aplicando o filtro estilo Roblox
            aviso = f"**{message.author.mention} disse:** {texto_censurado}\n\n⚠️ **[PhysChat]:** Mensagem censurada. Alerta de [{tema.upper()}]."
            await message.channel.send(aviso)
            
        except discord.Forbidden:
            print("[ERRO]: O PhysChat não conseguiu deletar a mensagem. Dê o cargo de Administrador a ele no servidor!")
        except discord.HTTPException as e:
            print(f"Ocorreu um erro de comunicação com o Discord: {e}")

    # Permite que outros comandos secundários do bot funcionem caso você os crie depois
    await bot.process_commands(message)

# =====================================================================
# EXECUÇÃO DO BOT (LIGAÇÃO DIRETA COM A INTERNET)
# =====================================================================
# COLE SEU TOKEN DO DISCORD PORTAL AQUI ENTRE AS ASPAS

TOKEN_DISCORD = os.environ.get("TOKEN_DISCORD")
bot.run(TOKEN_DISCORD)
