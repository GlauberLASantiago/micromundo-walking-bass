# Micromundo do walking bass

Aplicativo para escrever e ouvir linhas de contrabaixo sobre melodias e cifras em 4/4.

## Como abrir

Abra [index.html](index.html) no navegador, mantendo a pasta `audio` ao lado dele. Para levar o aplicativo em um arquivo único, use **Baixar app HTML** em **Como explorar**. Essa cópia inclui as sete gravações de bateria. Os bancos de som são carregados pela internet.

## Importação de MusicXML e MXL

Use **Importar MusicXML / MXL** (ao lado de **Música ou exercício** ou em **Como explorar**) para carregar partituras `.musicxml`, `.xml` ou `.mxl` diretamente no navegador, sem dependências externas. O importador aceita compassos `4/4`, `2/2` e `2/4` (convertido para `4/4`), lê cifras, melodia, sinais de repetição e linha de baixo quando presente, e mantém as obras importadas salvas no navegador e nos projetos `.json`.

## Bancos de som

O Micromundo usa os três [bancos MIDI.js](https://github.com/gleitz/midi-js-soundfonts) disponíveis no [ViToPaMoS](https://github.com/GlauberLASantiago/vitopamos). Cada faixa de melodia, baixo e acordes tem seu próprio seletor de banco e 128 instrumentos. O piano começa com MusyngKite e o vibrafone e o baixo com FluidR3 GM.

Para comparar os pianos, escolha um tempo da partitura, mantenha **Piano de cauda** em **Acordes** e alterne entre FluidR3 GM, FatBoy e MusyngKite. Clique no alto-falante após cada escolha para ouvir o mesmo acorde. Durante a reprodução, a troca entra em vigor quando as amostras estão prontas.

O projeto preserva as escolhas de cada faixa. Se MusyngKite estiver indisponível, o aplicativo tenta FatBoy e depois FluidR3 GM. Se nenhum banco carregar, ele usa sons locais.

## Bateria

Escolha uma gravação no seletor **Bateria** e defina o andamento da música no campo **BPM**, de 40 a 220. O nome da gravação informa o andamento de origem. É possível mudar a gravação durante a reprodução. A escolha fica salva no projeto.

| Gravação | BPM de origem |
| --- | ---: |
| Swing Drums 1 | 110 |
| Swing Drums 2 | 125 |
| Swing Drums 3 | 145 |
| Swing Drums 4 | 70 |
| Swing Drums 5 | 170 |
| Swing Drums 6 | 60 |
| Swing Drums 7, original do [BIAS](https://glauberlasantiago.github.io/BIAS-band-in-a-site/) | 130 |

Ao servir a pasta por HTTP, o aplicativo carrega o MP3 selecionado. Ao abrir o HTML diretamente do disco, usa uma cópia compacta da gravação inteira em `audio`. O ajuste de velocidade usa a razão entre o BPM da música e o BPM de origem. A altura do som também varia com a velocidade.

No último compasso da música, o último acorde termina em nota longa com fermata no baixo (semibreve quando há um acorde único no compasso 4/4, ou a figura correspondente quando há mais de um acorde) e a bateria dispara apenas o último ataque de encerramento da gravação selecionada.

## Manutenção

- Execute `python tools/baterias.py` com o FFmpeg instalado para recriar as cópias locais a partir dos sete MP3.
- Execute `python tools/repertorio.py` para conferir o repertório incorporado. Use `--atualizar` para regenerá-lo após editar as partituras de origem.

Desenvolvido pelo **professor Dr. Glauber Santiago** — DAC/UFSCar

Apoio do [Grupo de Pesquisa Horizonte](https://grupohorizonte.ufscar.br/) · [Website do Docente](https://servidores.ufscar.br/glauber/)
