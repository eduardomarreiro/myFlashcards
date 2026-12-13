"""Testes do tools/build.py pelo seu seam público: arquivo JSON em cards/<pasta>/ -> .apkg.

uv run --with genanki==0.13.1 --with gtts python -m unittest discover tests

O áudio (gTTS, que usa a rede) é trocado por um arquivo falso; todo o resto é real.
"""
import json
import sqlite3
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build  # noqa: E402

SEP = "\x1f"


def fake_synthesize(text, path, lang, tld, slow=False):
    Path(path).write_bytes(f"{lang}/{tld}/{slow}/{text}".encode())


class BuildTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.out = self.tmp / "out"
        self._old = (build.synthesize, build.AUDIO_CACHE)
        build.synthesize, build.AUDIO_CACHE = fake_synthesize, self.tmp / "audio"
        self.addCleanup(lambda: setattr(build, "synthesize", self._old[0]))
        self.addCleanup(lambda: setattr(build, "AUDIO_CACHE", self._old[1]))

    def write(self, folder, name, data):
        path = self.tmp / "cards" / folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def run_build(self, path):
        build.build(path, out_dir=self.out)
        return self.out / f"{path.stem}.apkg"

    def read(self, apkg):
        z = zipfile.ZipFile(apkg)
        z.extract("collection.anki2", self.tmp)
        con = sqlite3.connect(self.tmp / "collection.anki2")
        self.addCleanup(con.close)
        notes = [(g, m, f.split(SEP), t.split())
                 for g, m, f, t in con.execute("select guid, mid, flds, tags from notes order by id")]
        cards = con.execute(
            "select n.guid, c.ord, c.did, c.due from cards c join notes n on n.id=c.nid order by c.id").fetchall()
        decks = {int(k): v["name"] for k, v in json.loads(con.execute("select decks from col").fetchone()[0]).items()}
        models = {int(k): v["name"] for k, v in json.loads(con.execute("select models from col").fetchone()[0]).items()}
        media = sorted(json.loads(z.read("media")).values())
        return notes, cards, decks, models, media


class EnglishUnchangedTest(BuildTestCase):
    """Trava a saída do fluxo de inglês: campos, GUIDs, tags e nomes de áudio."""

    def test_notes_fields_guids_and_tags_are_the_same_as_before(self):
        path = self.write("en", "2026-01-02-teste.json", {
            "conversation": "2026-01-02-teste",
            "notes": [
                {"id": "01", "english": "My goal is **to get better at** speaking.", "portuguese": "Meu objetivo é melhorar.",
                 "context": "ctx <b>", "also": "alt", "you_said": "my goal is get better", "tip": "better AT",
                 "category": "correção"},
                {"id": "02", "english": "Let's **catch up** soon.", "portuguese": "Vamos nos falar logo.",
                 "context": "Despedida", "also": "", "you_said": "", "tip": "catch up = pôr a conversa em dia",
                 "category": "phrasal verb"},
            ],
        })
        notes, cards, decks, models, media = self.read(self.run_build(path))

        self.assertEqual(notes, [
            ("m)c)w--c>j", 1947265301, [
                'My goal is <span class="hl">to get better at</span> speaking.', "Meu objetivo é melhorar.",
                "my goal is get better", "better AT", "My goal is to get better at speaking.", "ctx &lt;b&gt;",
                "alt", "correção", "[sound:mylang-en-5aabc4351ab0c4a4.mp3]"],
             ["conversa-2026-01-02", "correção"]),
            ("yLH$JZuJ>q", 1947265301, [
                'Let\'s <span class="hl">catch up</span> soon.', "Vamos nos falar logo.", "",
                "catch up = pôr a conversa em dia", "Let's catch up soon.", "Despedida", "", "phrasal verb",
                "[sound:mylang-en-41befba8129776d2.mp3]"],
             ["conversa-2026-01-02", "phrasal-verb"]),
        ])
        self.assertEqual({c[2] for c in cards}, {1947265302})
        self.assertEqual(decks[1947265302], "Languages::English")
        self.assertEqual(models[1947265301], "English Sentence (EN/PT)")
        self.assertEqual(media, ["mylang-en-41befba8129776d2.mp3", "mylang-en-5aabc4351ab0c4a4.mp3"])

    def test_english_audio_is_us_english(self):
        path = self.write("en", "2026-01-02-teste.json", {
            "conversation": "2026-01-02-teste",
            "notes": [{"id": "01", "english": "Let's **catch up** soon.", "portuguese": "x", "context": "c",
                       "also": "", "you_said": "", "tip": "t", "category": "phrasal verb"}],
        })
        self.run_build(path)
        mp3 = self.tmp / "audio" / "mylang-en-41befba8129776d2.mp3"
        self.assertEqual(mp3.read_bytes(), b"en/us/False/Let's catch up soon.")


class FolderTest(BuildTestCase):
    def test_unknown_folder_is_an_error(self):
        path = self.write("fr", "2026-01-02-x.json", {"conversation": "2026-01-02-x", "notes": []})
        with self.assertRaises(SystemExit):
            build.build(path, out_dir=self.out)


if __name__ == "__main__":
    unittest.main()
