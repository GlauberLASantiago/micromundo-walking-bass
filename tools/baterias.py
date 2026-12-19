"""Gera as cópias compactas para abrir o HTML localmente, sem servidor."""

import base64
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    dest = ROOT / "audio"
    dest.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        for number in range(1, 8):
            source, = ROOT.glob(f"Swing Drums {number} - *BPM.mp3")
            output = Path(directory) / f"{number}.mp3"
            subprocess.run([
                "ffmpeg", "-nostdin", "-v", "error", "-i", str(source),
                "-map", "0:a:0", "-map_metadata", "-1", "-ar", "32000",
                "-codec:a", "libmp3lame", "-b:a", "96k", str(output),
            ], check=True)
            # O navegador permite carregar scripts vizinhos por file://, mas bloqueia
            # fetch() dos MP3. Só o arquivo da bateria selecionada precisa ser lido.
            data = base64.b64encode(output.read_bytes()).decode("ascii")
            script = f'document.currentScript.audioData="{data}";\n'
            (dest / f"swing-{number}.js").write_text(script, encoding="ascii")
            print(source.name, len(data))


if __name__ == "__main__":
    main()
