# /// script
# requires-python = ">=3.11"
# dependencies = ["genanki==0.13.1", "gtts>=2.5"]
# ///
"""Valida um arquivo de cartões e gera o .apkg.

uv run tools/build.py cards/en/AAAA-MM-DD-tema.json
uv run tools/build.py --list
"""
import hashlib
import html
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "cards"
AUDIO_CACHE = ROOT / ".cache" / "audio"

# ---------------------------------------------------------------- inglês (cards/en)

# IDs fixos: identificam o tipo de nota e o baralho na coleção do Anki.
MODEL_ID = 1947265301
MODEL_NAME = "English Sentence (EN/PT)"
DECK_ID = 1947265302
DECK_NAME = "Languages::English"

MAX_NOTES = 10  # não vale para fotos de caderno ("source": "caderno")
SOURCES = ["caderno"]
CATEGORIES = ["correção", "naturalidade", "phrasal verb", "expressão", "collocation", "vocabulário", "gramática"]
KEYS = ["id", "english", "portuguese", "context", "also", "you_said", "tip", "category"]
REQUIRED = ["id", "english", "portuguese", "context", "tip", "category"]
# A ordem dos campos é a do Anki: só acrescente no fim.
FIELDS = ["English", "Portuguese", "YouSaid", "Tip", "EnglishPlain", "Context", "Also", "Category", "Audio"]

_HEAD = ('{{#Category}}<div class="cat">{{Category}}</div>{{/Category}}'
         '{{#Context}}<div class="ctx">{{Context}}</div>{{/Context}}')
_AUDIO = "{{#Audio}}<div>{{Audio}}</div>{{/Audio}}{{^Audio}}{{tts en_US:EnglishPlain}}{{/Audio}}"
_EXTRAS = ('{{#Also}}<div class="lbl">Também se diz</div><div class="also">{{Also}}</div>{{/Also}}\n'
           '{{#YouSaid}}<div class="lbl">Você disse</div><div class="said">{{YouSaid}}</div>{{/YouSaid}}\n'
           '{{#Tip}}<div class="tip">💡 {{Tip}}</div>{{/Tip}}')

TEMPLATES = [
    {
        "name": "Sentence (EN → PT)",
        "qfmt": _HEAD + "<div>{{English}}</div>" + _AUDIO,
        "afmt": '{{FrontSide}}<hr id=answer><div class="pt">{{Portuguese}}</div>\n' + _EXTRAS,
    },
    {
        "name": "Reverse (PT → EN)",
        "qfmt": _HEAD + '<div class="pt" style="font-size:24px;color:inherit">{{Portuguese}}</div>'
                '<div class="lbl">Diga em inglês</div>',
        "afmt": "{{FrontSide}}<hr id=answer><div>{{English}}</div>" + _AUDIO + "\n" + _EXTRAS,
    },
]

CSS = """.card { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 24px; text-align: center; color: #1c1c1e; background: #fff; line-height: 1.45; padding: 12px; }
.nightMode .card, .card.nightMode { color: #f2f2f2; background: #1e1e1e; }
.hl { color: #e8590c; font-weight: 700; }
.nightMode .hl { color: #ff922b; }
.pt { font-size: 20px; color: #555; margin-top: 10px; }
.nightMode .pt { color: #bbb; }
.said { font-size: 16px; color: #c92a2a; margin-top: 4px; text-decoration: line-through; }
.nightMode .said { color: #ff8787; }
.tip { font-size: 15px; color: #1971c2; margin-top: 14px; }
.nightMode .tip { color: #74c0fc; }
.lbl { font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: #999; margin-top: 18px; }
.cat { font-size: 11px; text-transform: uppercase; letter-spacing: .08em; color: #999; }
.ctx { font-size: 14px; font-style: italic; color: #888; margin-bottom: 14px; }
.also { font-size: 17px; margin-top: 4px; }
"""


# ------------------------------------------------------------ compartilhado


@dataclass(frozen=True)
class Voice:
    """Voz do Google Tradutor (gTTS). O prefixo faz parte do nome do arquivo de áudio no Anki."""
    prefix: str
    lang: str
    tld: str
    slow: bool = False


EN_VOICE = Voice("mylang-en", "en", "us")


def plain(english):
    return english.replace("**", "")


def normalize(text):
    return " ".join(re.findall(r"[\w']+", plain(text).lower()))


def escape(text):
    return html.escape(text, quote=False)


def to_html(english):
    return re.sub(r"\*\*(.+?)\*\*", r'<span class="hl">\1</span>', escape(english))


def audio_name(text, voice=EN_VOICE):
    return f"{voice.prefix}-{hashlib.sha1(text.encode()).hexdigest()[:16]}.mp3"


def synthesize(text, path, lang, tld, slow=False):
    from gtts import gTTS

    gTTS(text, lang=lang, tld=tld, slow=slow).save(str(path))


def audio_file(text, voice=EN_VOICE):
    """MP3 do texto na voz do Google Tradutor, com cache em .cache/audio."""
    path = AUDIO_CACHE / audio_name(text, voice)
    if not path.exists():
        AUDIO_CACHE.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(".part")
        synthesize(text, partial, voice.lang, voice.tld, voice.slow)
        partial.replace(path)
    return path


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def other_files(path):
    """Os outros arquivos de cartões da mesma pasta (JSON que não é um objeto fica de fora)."""
    for other in sorted(path.parent.glob("*.json")):
        if other.resolve() != path.resolve():
            data = load(other)
            if isinstance(data, dict):
                yield other, data


@dataclass
class Package:
    decks: list
    media: list
    notes: int
    cards: int


# ------------------------------------------------------------ inglês: cards/en


def validate_en(path, data):
    errors = []
    notes = data.get("notes", [])
    if data.get("conversation") != path.stem:
        errors.append(f'"conversation" deve ser "{path.stem}"')
    if not re.match(r"\d{4}-\d{2}-\d{2}-", path.stem):
        errors.append("o nome do arquivo deve começar com AAAA-MM-DD-")
    source = data.get("source")
    if source is not None and source not in SOURCES:
        errors.append(f'"source" deve ser um de {", ".join(SOURCES)} ou ficar de fora')
    if not notes:
        errors.append("use ao menos 1 nota")
    elif source != "caderno" and len(notes) > MAX_NOTES:
        errors.append(f"use de 1 a {MAX_NOTES} notas (há {len(notes)})")

    seen = {}
    for other, other_data in other_files(path):
        for note in other_data["notes"]:
            seen[normalize(note["english"])] = other.name

    ids = set()
    for position, note in enumerate(notes, 1):
        label = f"nota {note.get('id', position)}"
        missing = [k for k in KEYS if not isinstance(note.get(k), str)]
        if missing:
            errors.append(f"{label}: faltam os campos de texto {', '.join(missing)}")
            continue
        for key in REQUIRED:
            if not note[key].strip():
                errors.append(f'{label}: "{key}" está vazio')
        if note["id"] in ids:
            errors.append(f"{label}: id repetido")
        ids.add(note["id"])
        if note["category"] not in CATEGORIES:
            errors.append(f"{label}: categoria deve ser uma de {', '.join(CATEGORIES)}")
        if note["category"] == "correção" and not note["you_said"].strip():
            errors.append(f'{label}: correção exige "you_said"')
        if note["english"].count("**") < 2 or note["english"].count("**") % 2:
            errors.append(f"{label}: marque a lição em english com **…**")
        key = normalize(note["english"])
        if key in seen:
            errors.append(f"{label}: frase já existe em {seen[key]}")
        seen[key] = path.name
    return errors


def package_en(path, data):
    import genanki

    model = genanki.Model(MODEL_ID, MODEL_NAME, fields=[{"name": f} for f in FIELDS],
                          templates=TEMPLATES, css=CSS)
    deck = genanki.Deck(DECK_ID, DECK_NAME)
    date = path.stem[:10]
    extra_tags = [data["source"]] if data.get("source") else []
    media = []
    for note in data["notes"]:
        audio = audio_file(plain(note["english"]), EN_VOICE)
        media.append(str(audio))
        values = {
            "English": to_html(note["english"]),
            "Portuguese": escape(note["portuguese"]),
            "YouSaid": escape(note["you_said"]),
            "Tip": escape(note["tip"]),
            "EnglishPlain": escape(plain(note["english"])),
            "Context": escape(note["context"]),
            "Also": escape(note["also"]),
            "Category": note["category"],
            "Audio": f"[sound:{audio.name}]",
        }
        deck.add_note(genanki.Note(
            model=model,
            fields=[values[f] for f in FIELDS],
            guid=genanki.guid_for(data["conversation"], note["id"]),
            tags=[f"conversa-{date}", note["category"].replace(" ", "-"), *extra_tags],
        ))
    return Package([deck], media, len(data["notes"]), 2 * len(data["notes"]))


def list_en():
    for path in sorted((CARDS / "en").glob("*.json")):
        for note in load(path)["notes"]:
            print(f"{path.stem} | {note['english']} | {note.get('tip', '')}")


# -------------------------------------------------------------------- pastas


@dataclass(frozen=True)
class Folder:
    validate: object  # (path, data) -> erros
    package: object   # (path, data) -> Package
    list: object


FOLDERS = {
    "en": Folder(validate_en, package_en, list_en),
}


def folder_of(path):
    folder = FOLDERS.get(path.parent.name)
    if folder is None:
        sys.exit(f'Pasta desconhecida "{path.parent.name}": use um arquivo em cards/{{{",".join(FOLDERS)}}}/')
    return folder


def validate(path):
    return folder_of(path).validate(path, load(path))


def build(path, out_dir=None):
    import genanki

    folder = folder_of(path)
    errors = validate(path)
    if errors:
        sys.exit("Cartões inválidos:\n- " + "\n- ".join(errors))

    package = folder.package(path, load(path))
    out = (out_dir or ROOT / "out") / f"{path.stem}.apkg"
    out.parent.mkdir(parents=True, exist_ok=True)
    genanki.Package(package.decks, media_files=package.media).write_to_file(str(out))
    print(f"{package.notes} notas ({package.cards} cartões) em {out}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if args == ["--list"]:
        list_en()
    elif len(args) == 1:
        build(Path(args[0]).resolve())
    else:
        sys.exit(__doc__)
