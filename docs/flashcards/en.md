# Flashcards de inglês

Inglês americano. Qualidade acima de quantidade.

## Passos

1. **Obter a conversa inteira**, com as falas dos dois lados. Se for um link, abra com a ferramenta de navegador ou de leitura web; se não vier a conversa completa, peça o texto colado. Salve o texto em `conversations/AAAA-MM-DD-tema.md` (pasta fora do Git).
2. **Ver o que já existe:** `uv run tools/build.py --list`.
3. **Selecionar** as notas pelos critérios abaixo, percorrendo a conversa até o fim antes de escolher.
4. **Escrever** `cards/en/AAAA-MM-DD-tema.json` no formato abaixo.
5. **Gerar:** `uv run tools/build.py cards/en/AAAA-MM-DD-tema.json`. Corrija o que o script apontar até sair o `.apkg` em `out/`.
6. **Responder** em português com: o caminho do `.apkg` (importar com dois cliques), uma tabela das notas (inglês, português, categoria), o que ficou de fora e os trechos duvidosos.

## Seleção

No máximo **10 notas** por conversa. Menos é melhor que preencher cota. Ordem de prioridade:

1. Erros do usuário que se repetem ou que mudam o sentido.
2. O que o usuário tentou dizer e não conseguiu (travou, usou português, deu a volta).
3. Frases corretas mas pouco naturais, com a versão do dia a dia.
4. Phrasal verbs, expressões idiomáticas, collocations e vocabulário novos que o usuário tem chance real de reutilizar.
5. Construções gramaticais que destravam outras frases.

- **Uma lição por nota, uma nota por lição.** Vários exemplos do mesmo erro viram uma única nota com a frase mais útil. Lição já presente em `--list` fica de fora, a não ser que o usuário tenha errado de novo: aí crie uma frase nova, em outro contexto.
- Fica de fora o que o usuário já usa bem, o óbvio e o que só serve para aquela conversa.
- **Conversas por voz:** um "erro" que pode ser da transcrição (nome próprio estranho, palavra que soa igual, pontuação) não vira nota; liste como trecho duvidoso.
- Pedidos feitos ao assistente ("make flashcards") valem como prática da língua só se a lição for reutilizável.

## A nota

Cada nota gera dois cartões, **EN→PT** e **PT→EN**, de igual importância. O PT→EN treina formular a frase.

| Campo JSON | Regra |
|---|---|
| `id` | `"01"`, `"02"`… na ordem de prioridade. Mantenha ao revisar, para reimportar atualizar em vez de duplicar. |
| `english` | Frase completa e natural, de preferência no assunto da conversa, até ~15 palavras. Marque o trecho que é a lição com `**…**`. |
| `portuguese` | Como um brasileiro diria, não tradução palavra por palavra. Específica o bastante para levar à frase em inglês. |
| `context` | Situação em poucas palavras ("falando de culinária", "no trabalho, informal"). Aparece na frente: não pode entregar a resposta em inglês. |
| `also` | Outra forma natural de dizer a frase inteira. `""` se não houver uma boa. |
| `you_said` | O que o usuário disse de fato. Obrigatório em `correção`; `""` quando ele não tentou dizer isso. |
| `tip` | Obrigatória, em português, uma linha: o **porquê** ou a armadilha ("doubt = desconfiança; dúvida = question"), não a tradução repetida. |
| `category` | `correção`, `naturalidade`, `phrasal verb`, `expressão`, `collocation`, `vocabulário` ou `gramática`. Erro do usuário é sempre `correção`. |

Áudio (voz do Google Tradutor, americana), deck (`Languages::English`), tags e visual são aplicados pelo script.

## Formato do arquivo

```json
{
  "conversation": "2026-01-15-culinaria",
  "skipped": ["a apple → an apple: já existe"],
  "notes": [
    {
      "id": "01",
      "english": "I **haven't tried** this recipe yet.",
      "portuguese": "Ainda não testei essa receita.",
      "context": "falando de culinária",
      "also": "I still haven't made this recipe.",
      "you_said": "I did not tried this recipe",
      "tip": "yet pede present perfect: haven't + particípio",
      "category": "correção"
    }
  ]
}
```

`conversation` é igual ao nome do arquivo. `source` é opcional e só existe em fotos de caderno (`"caderno"`).

## Fotos de caderno

Uma ou mais fotos de páginas de caderno com pares inglês → português (`monkey = macaco`, `give up = desistir`) seguem os passos acima, com estas diferenças. Várias fotos na mesma mensagem viram um único arquivo e um único `.apkg`.

**Ler a página**

- Descubra o padrão de cada página antes de transcrever: `=`, seta, termo e tradução em cores diferentes, ou frase longa com a tradução nas linhas de baixo. O padrão pode mudar de uma página para outra.
- Item ilegível ou que foge do padrão não vira nota: vai para os trechos duvidosos, com a leitura provável.
- Salve a transcrição (os pares como estão escritos) em `conversations/AAAA-MM-DD-caderno-tema.md`. A foto não é guardada.

**Selecionar**

- Todo par vira nota, **sem o limite de 10**. Ficam de fora, listados em "ficou de fora": termo já treinado, termo idêntico nas duas línguas (`banana = banana`) e o que estiver ilegível.
- `id` segue a ordem de leitura das páginas; itens descartados não ocupam número.

**Termo já treinado**

Vale para palavra ou expressão solta. Está treinado o termo que é a lição de um trecho `**…**`, em uma frase de `--list` ou em outra nota deste mesmo arquivo. Não crie outra frase para ele.

- Palavra fora do destaque só apareceu de passagem: vira nota.
- Cada conjugação verbal é um termo próprio (`walk`, `walks`, `walked` e `walking` são quatro), também dentro de expressão (`**getting better**` não cobre `get better`).
- Plural é o mesmo termo (`part` = `parts`).
- Outro sentido é termo novo (`board` = tábua já treinado não cobre `board` = quadro).
- Expressão é um termo próprio: `**get better**` não cobre `get up` nem `get`.
- Frase completa do caderno vira nota mesmo contendo um termo treinado, com o destaque no trecho novo. Fica de fora se a frase já existe ou não traz nada novo.
- Em "ficou de fora", mostre ao lado de cada termo treinado a frase que causou o descarte, para o usuário poder discordar.

**A nota**

- Palavra ou expressão solta vira uma frase de exemplo natural, com o termo marcado em `**…**`. Frase completa do caderno é usada como está (corrigida, se preciso), marcando o trecho central.
- `context`: crie uma situação plausível para a frase de exemplo.
- `you_said`: sempre `""`. `category` segue o tipo do termo (`vocabulário`, `phrasal verb`, `expressão`…), nunca `correção`.
- Tradução ruim ou erro de grafia no caderno: corrija na nota. Se a correção ensinar algo, explique na `tip`.

**Arquivo**

- `cards/en/AAAA-MM-DD-caderno-tema.json`, com `"source": "caderno"` no topo (o script então dispensa o limite de 10 e acrescenta a tag `caderno`).

**Responder**

Como no passo 6, com a tabela ganhando a coluna **no caderno** (o par como foi escrito) e, depois dela, o bloco **Traduções ajustadas**: cada par corrigido, como estava → como ficou, e o motivo em poucas palavras.
