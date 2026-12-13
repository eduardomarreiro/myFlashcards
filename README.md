# My Flashcards

Transforme suas conversas de prática de inglês em flashcards para o [Anki](https://apps.ankiweb.net/).

Você conversa normalmente no ChatGPT ou no Claude, entrega a conversa a um agente de código (como o Claude Code) aberto neste projeto e recebe um arquivo `.apkg` pronto para importar. Não há aplicativo nem servidor: o agente lê as regras do repositório, escolhe o que vale a pena aprender e um script monta o pacote.

Feito para quem fala **português (Brasil)** e estuda **inglês americano**.

## O que você recebe

Cada nota gera dois cartões:

- **EN → PT:** você lê e ouve a frase em inglês e entende o sentido.
- **PT → EN:** você lê em português e precisa formular a frase em inglês.

Além da frase e da tradução, a nota traz:

| Campo | Para que serve |
|---|---|
| Contexto | Situação em que a frase é dita, mostrada na frente do cartão |
| Também se diz | Outra forma natural, para você não se reprovar à toa |
| Você disse | O que você falou na conversa, quando foi um erro |
| Dica | O porquê ou a armadilha, em uma linha |
| Categoria | correção, naturalidade, phrasal verb, expressão, collocation, vocabulário ou gramática |
| Áudio | Voz do Google Tradutor com sotaque americano |

São no máximo **10 notas (20 cartões) por conversa** (fotos de caderno não têm limite), priorizando os erros que se repetem e o que você tentou dizer e não conseguiu. Frases que já viraram cartão não são repetidas.

## Requisitos

- [Anki](https://apps.ankiweb.net/) no computador. Testado na versão 26.09.5.
- [uv](https://docs.astral.sh/uv/getting-started/installation/), que instala o Python e as dependências sozinho.
- Um agente de código que leia `AGENTS.md` ou `CLAUDE.md`. Pensado para o [Claude Code](https://claude.com/claude-code) e o Codex.
- [Git](https://git-scm.com/downloads), para baixar o projeto.
- Internet, para gerar o áudio.

Testado no Windows. O Codex, o macOS e o Linux ainda não foram testados.

## Preparar o computador

Só é preciso fazer isto uma vez em cada computador.

1. Instale o [Anki](https://apps.ankiweb.net/) e abra-o uma vez, para criar o seu perfil.
2. Instale o `uv`. No Windows (PowerShell):

   ```powershell
   winget install --id=astral-sh.uv -e
   ```

3. Abra um terminal novo e confira:

   ```powershell
   uv --version
   ```

4. Baixe o projeto:

   ```powershell
   git clone https://github.com/eduardomarreiro/myFlashcards
   ```

5. Entre na pasta do projeto:

   ```powershell
   cd myFlashcards
   ```

6. Teste o script. Este comando lista as frases que já viraram cartão:

   ```powershell
   uv run tools/build.py --list
   ```

Não há outras dependências para instalar: o `uv` baixa o Python e as bibliotecas quando o script precisa.

No começo, a lista mostra as três frases do arquivo de exemplo, [`cards/en/2000-01-01-exemplo.json`](cards/en/2000-01-01-exemplo.json). Para testar o processo inteiro, gere o pacote dele com `uv run tools/build.py cards/en/2000-01-01-exemplo.json`. Depois, apague o arquivo: enquanto ele existir, essas frases contam como já treinadas.

## Como usar

### 1. Pratique

Converse em inglês no ChatGPT ou no Claude, por texto ou voz.

### 2. Entregue a conversa ao agente

Abra o agente dentro da pasta do projeto. No Claude Code, pelo terminal:

```powershell
claude
```

No app do Claude para computador, abra uma sessão na aba **Code** com a pasta do projeto.

Depois, cole a conversa, anexe um arquivo ou envie um link compartilhado. Por exemplo:

```text
Gere os flashcards desta conversa:

<cole aqui a conversa inteira>
```

Inclua as suas falas e as do assistente.

> **Sobre links:** a leitura de links compartilhados ainda não foi testada. Se o agente não conseguir abrir a conversa inteira, ele pede o texto. Lembre que qualquer pessoa com o link consegue ler a conversa.

#### Fotos de caderno

Também dá para enviar fotos de páginas de caderno com pares em inglês e português, como `monkey = macaco` ou uma frase com a tradução na linha de baixo. Anexe uma ou mais fotos e peça "Gere os flashcards destas fotos". Cada par vira uma nota com frase de exemplo, sem o limite de 10. Palavras que já foram o destaque de um cartão não ganham frase nova e aparecem no resumo, em "ficou de fora"; traduções ruins são corrigidas e aparecem no resumo, em **Traduções ajustadas**. Os cartões recebem a tag `caderno`.

### 3. Confira o resumo

O agente responde com o caminho do arquivo gerado, uma tabela das notas, o que ficou de fora e os trechos duvidosos (comuns em conversas por voz, por erro de transcrição).

Se não gostar de algo, peça o ajuste: "troque a nota 3", "tire a 5", "essa frase ficou formal demais". O agente altera o arquivo em `cards/en/` e gera o `.apkg` de novo.

### 4. Importe no Anki

Dê dois cliques no `.apkg` da pasta `out/`, ou use **Arquivo → Importar** no Anki.

Na primeira importação, o Anki cria o baralho `Languages::English` e o tipo de nota. Reimportar o mesmo arquivo não duplica cartões, e reimportar uma versão corrigida atualiza as notas.

### 5. Corrigir ou remover depois de importar

- **Corrigir:** peça o ajuste ao agente e importe o novo `.apkg`. A nota é atualizada e o histórico de revisão continua.
- **Remover:** reimportar **não apaga** notas. Exclua a nota no **Painel** (*Browse*) do Anki e peça ao agente para tirá-la também do arquivo em `cards/en/`.

### 6. Estudar no celular

Sincronize o Anki no computador depois de importar e, em seguida, no celular. O áudio vai junto, como mídia.

Se o Anki pedir um **envio completo** (acontece quando o tipo de nota muda), escolha com cuidado: **Upload** mantém o que está no computador, **Download** substitui pelo que está no AnkiWeb. Antes de mudar campos ou modelos, sincronize todos os aparelhos.

## Configuração recomendada do Anki

Na engrenagem do baralho `Languages::English`, em **Opções**:

- **Novos cartões por dia:** comece com 10 e suba para 16 se sobrar tempo. 16 dão cerca de 160 respostas por dia, perto de 1 hora de estudo no ritmo de frases.
- **FSRS:** ative.
- **Enterrar irmãos** (novos e de revisão): ative, para as duas direções da mesma frase não aparecerem no mesmo dia.

Esses números são um ponto de partida; ajuste ao tempo que você tem.

## Personalização

| Quero mudar… | Onde |
|---|---|
| O que vira cartão, o limite por conversa e como escrever cada campo | [`docs/flashcards/en.md`](docs/flashcards/en.md) |
| O visual dos cartões | `CSS` e `TEMPLATES` em [`tools/build.py`](tools/build.py) |
| O nome do baralho | `DECK_NAME` em [`tools/build.py`](tools/build.py) |
| O nome do tipo de nota | `MODEL_NAME` em [`tools/build.py`](tools/build.py) |

O limite de notas e a lista de categorias também são conferidos pelo script (`MAX_NOTES` e `CATEGORIES`): ao mudá-los, altere os dois lugares.

Depois da primeira importação, não mude `MODEL_ID` nem a ordem dos campos em `FIELDS`, ou o Anki passará a tratar os cartões como um tipo de nota diferente.

## Executar sem agente

Você também pode escrever os cartões à mão. Crie `cards/en/AAAA-MM-DD-tema.json` no formato descrito em [`docs/flashcards/en.md`](docs/flashcards/en.md#formato-do-arquivo) e rode:

```bash
uv run tools/build.py cards/en/AAAA-MM-DD-tema.json
```

Para ver as frases que já existem:

```bash
uv run tools/build.py --list
```

## Estrutura

```text
AGENTS.md              instruções que o agente lê automaticamente
CLAUDE.md              aponta o Claude Code para o AGENTS.md
docs/flashcards/en.md  regras de seleção e formato dos cartões
tools/build.py         valida os cartões, gera o áudio e o .apkg
tests/                 testes do build (sem rede)
cards/en/              cartões de cada conversa (só no seu computador)
conversations/         conversas originais (só no seu computador)
out/                   pacotes .apkg gerados (só no seu computador)
```

Para rodar os testes:

```powershell
uv run --with genanki --with gtts python -m unittest discover tests
```

## Backup

Os cartões e o histórico de estudo ficam no Anki, não neste projeto. Para guardar uma cópia, use **Arquivo → Exportar** e escolha o pacote da coleção (`.colpkg`).

Importar um `.colpkg` **substitui a coleção inteira**, inclusive o que você estudou depois do backup.

## Privacidade

- Seus cartões (`cards/en/`), conversas (`conversations/`) e pacotes (`out/`) ficam no seu computador: o `.gitignore` os deixa fora do Git. Só o arquivo de exemplo é versionado. Para guardar seus cartões no Git, use um repositório privado e ajuste o `.gitignore`.
- Para gerar o áudio, cada frase em inglês é enviada ao Google.
- A conversa é processada pelo provedor do agente que você usar.

## Problemas comuns

| Problema | O que fazer |
|---|---|
| `uv` não é reconhecido | Abra um terminal novo depois de instalar. |
| O agente não segue as regras | Confira se ele foi aberto na pasta do projeto e peça: "siga o AGENTS.md". |
| `Cartões inválidos: …` | O script diz qual nota e qual campo corrigir. O agente costuma resolver sozinho. |
| Erro ao gerar o áudio | Confira a internet e tente de novo. O áudio usa a biblioteca [gTTS](https://github.com/pndurette/gTTS), que depende de um serviço não oficial do Google e pode falhar ou mudar. |
| Os cartões PT → EN não aparecem | Eles entram na fila de cartões novos. Aumente o limite diário ou continue estudando. |

## Licença

[MIT](LICENSE).
