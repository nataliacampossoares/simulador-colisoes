# Simulador de Colisões

Simulação em 2D de colisões elásticas entre esferas, feita em Python com tkinter.
As esferas começam com posições e velocidades aleatórias e colidem entre si e com as paredes da janela.

Trabalho da disciplina de Física, feito por Natália.

## Como rodar

Precisa só do Python 3 com tkinter (no Ubuntu: `sudo apt install python3-tk`, se não vier instalado).

```
python3 colisoes.py
```

A janela abre e a simulação começa na hora, com os valores padrão.

Também dá pra escolher os parâmetros pela linha de comando:

```
python3 colisoes.py -n 30 --vel 300 --dt 0.001 --largura 1000 --altura 700
```

| Opção | O que é | Padrão |
|---|---|---|
| `-n` | número de esferas | 15 |
| `--largura` | largura da janela (pixels) | 900 |
| `--altura` | altura da janela (pixels) | 600 |
| `--vel` | velocidade média (pixels/s) | 200 |
| `--dt` | intervalo de tempo da integração (s) | 0.002 |

Para ver a lista de opções: `python3 colisoes.py -h`

## Controles

- **M**: mostra ou esconde os vetores de momento linear de cada esfera.

No canto da janela aparecem o momento linear total e a energia cinética total.

## Como funciona

A cada passo de tempo `dt`:

1. As posições são atualizadas: `x(novo) = x(atual) + vx * dt` (e o mesmo para y).
2. Colisão com as paredes: a componente da velocidade perpendicular à parede inverte de sinal.
3. Colisão entre esferas: quando a distância entre os centros é menor que 2 vezes o raio, a velocidade de cada esfera é decomposta em uma componente **normal** (na linha que liga os centros) e uma **tangencial** (perpendicular a ela).
   - Na tangente não há força, então a componente não muda.
   - Na normal, com massas iguais e choque elástico, as esferas trocam as componentes normais (conservação do momento linear e da energia cinética).
   - Depois as velocidades são recompostas em vx e vy.

Nas colisões entre esferas o momento linear total se conserva. Ele só varia quando uma esfera bate na parede, porque a parede exerce uma força externa. A energia cinética total fica praticamente constante.

## Arquivos

- `colisoes.py`: código da simulação.

## Vídeo

Explicação do código e da física: https://youtu.be/9GnCLyaVLJM
