"""Başlatıcının anahtar denetimi. Google'a bağlanmaz."""
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import baslat


@pytest.fixture
def ortam(tmp_path, monkeypatch):
    (tmp_path / ".env.example").write_text("# not\nGEMINI_API_KEY=\nGEMINI_MODEL=m\n", encoding="utf-8")
    monkeypatch.setattr(baslat, "KOK", tmp_path)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(baslat.sys.stdin, "isatty", lambda: True, raising=False)
    monkeypatch.setattr(baslat, "anahtar_durumu", lambda a: a == "iyi-1")
    girilen = []
    monkeypatch.setattr(baslat.getpass, "getpass", lambda _: girilen.pop(0))
    return tmp_path / ".env", girilen


def test_yanlis_anahtar_yeniden_sorulur(ortam):
    env, girilen = ortam
    girilen += ["kotu", "\x16 iyi-1\r"]
    baslat.anahtar_iste()
    assert env.read_text(encoding="utf-8") == "# not\nGEMINI_API_KEY=iyi-1\nGEMINI_MODEL=m\n"


def test_kayitli_gecersiz_anahtar_degistirilir(ortam):
    env, girilen = ortam
    env.write_text("GEMINI_API_KEY=kotu\nGEMINI_MODEL=ozel\n", encoding="utf-8")
    girilen += ["iyi-1"]
    baslat.anahtar_iste()
    assert env.read_text(encoding="utf-8") == "GEMINI_API_KEY=iyi-1\nGEMINI_MODEL=ozel\n"
    baslat.anahtar_iste()  # geçerliyse yeniden sormaz


def test_bos_gecilebilir(ortam):
    env, girilen = ortam
    girilen += [""]
    baslat.anahtar_iste()
    assert not env.exists()


@pytest.mark.parametrize("kod,beklenen", [(200, True), (400, False), (403, False), (503, None)])
def test_anahtar_durumu(monkeypatch, kod, beklenen):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): ...

        def do_GET(self):
            self.send_response(kod)
            self.end_headers()

    s = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    monkeypatch.setattr(baslat, "MODELLER", f"http://127.0.0.1:{s.server_port}/")
    assert baslat.anahtar_durumu("x") is beklenen
    s.shutdown()
