# Micromundo do walking bass

Aplicativo para escrever e ouvir linhas de contrabaixo sobre melodias e cifras em 4/4.

## Como abrir

Abra [index.html](index.html) no navegador, mantendo a pasta `audio` ao lado dele. Para levar o aplicativo em um arquivo único, use **Baixar app HTML** em **Como explorar**. Essa cópia inclui as sete gravações de bateria. Os timbres FluidR3 GM são carregados pela internet.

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

## Manutenção

- Execute `python tools/baterias.py` com o FFmpeg instalado para recriar as cópias locais a partir dos sete MP3.
- Execute `python tools/repertorio.py` para conferir o repertório incorporado. Use `--atualizar` para regenerá-lo após editar as partituras de origem.

Desenvolvido pelo **professor Dr. Glauber Santiago** — DAC/UFSCar

Apoio do [Grupo de Pesquisa Horizonte](https://grupohorizonte.ufscar.br/) · [Website do Docente](https://servidores.ufscar.br/glauber/)
